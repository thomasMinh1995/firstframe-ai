"""Check what reaches each provider, without grading synthetic prose as model output."""

import json

import pytest
from test_generate_workflow import FakeProvider, create_story_generation_service
from test_projects import payload, project_client  # noqa: F401
from test_scene_staging import generate as stage
from test_scene_staging import staging  # noqa: F401
from test_screenplay_review import review, reviewing  # noqa: F401
from test_screenplay_writing import adopt, generate, writing  # noqa: F401


@pytest.fixture
def craft_trial(monkeypatch):
    monkeypatch.setenv("FIRSTFRAME_SCENE_CRAFT_TRIAL", "true")


@pytest.fixture
def craft_context(craft_trial):
    provider = FakeProvider()
    create_story_generation_service(provider=provider).generate(
        "A father waits in silence while his daughter packs. She leaves before he speaks."
    )
    _, plan, critique = provider.requests
    assert "Ground emotional turns" in plan.instructions
    assert "Apply craft guidance" in critique.instructions or "Chỉ xét chi tiết" in critique.instructions
    knowledge = plan.input_text.split("Short-film domain knowledge:\n")[1]
    rubric = critique.input_text.split("Short-film story rubric:\n")[1]
    rules = json.JSONDecoder().raw_decode(knowledge)[0]["film_rules"]
    criteria = json.loads(rubric)["rubric"]["criteria"]
    return (
        {r["rule"]: r["guidance"] for r in rules},
        {c["name"]: c["evaluation_guidance"] for c in criteria},
    )


@pytest.mark.parametrize(
    "rule,criterion,cue",
    [
        ("Show, don't tell.", "Emotional Impact", "observable behavior"),
        ("Let compatible actions overlap.", "Story Clarity", "causal order"),
        ("Keep dialogue under pressure.", "Character", "speaker's aim"),
        ("Use silence deliberately.", "Emotional Impact", "sound or silence"),
        ("Let objects carry meaning.", "Story Clarity", "decorative detail"),
    ],
)
def test_planning_and_critique_share_craft_guidance(craft_context, rule, criterion, cue):
    rules, criteria = craft_context
    assert cue in rules[rule].lower()
    assert cue in criteria[criterion].lower()


def test_writer_respects_sequence_and_quiet_beats(writing):  # noqa: F811
    client, provider, project, _ = writing
    response, _ = generate(client, project)
    assert response.status_code == 200
    (request,) = provider.requests
    for cue in (
        "visible or audible",
        "causal order",
        "speaker's aim",
        "deliberate silence",
        "decorative detail",
    ):
        assert cue in request.instructions.lower()
    assert response.json()["screenplay"] == project["screenplay"]


def test_staging_keeps_craft_optional_and_within_existing_fields(staging):  # noqa: F811
    client, provider, project = staging
    response, _ = stage(client, project)
    assert response.status_code == 200
    (request,) = provider.requests
    assert "compatible actions" in request.instructions
    assert "existing fields" in request.instructions
    assert response.json()["scene_outline"] == project["scene_outline"]


def test_quiet_action_needs_no_extra_gesture_or_dialogue(reviewing, craft_trial):  # noqa: F811
    client, provider, project, _ = reviewing
    provider.mode = "empty"
    response, _ = review(client, project)
    assert response.status_code == 200
    (request,) = provider.requests
    assert "Con gái nhìn thư, chưa mở." in request.input_text
    assert "sound or silence" in request.instructions
    assert "style alone" in request.instructions
    assert response.json()["screenplay_reviews"][-1]["notes"] == []


def test_fixed_quiet_scene_keeps_only_author_actions_in_order():
    from test_screenplay_composition import CompositionProvider, fixed_beats, saved, write_scene

    proposal = saved("quiet-open-ending")
    beats, _ = fixed_beats(proposal)
    provider = CompositionProvider()
    result = write_scene(proposal, provider)
    (request,) = provider.requests
    assert "speaker's aim" in request.instructions
    assert [(b.kind, b.text) for b in result.scene.blocks] == [("action", text) for text in beats]


@pytest.mark.parametrize(
    "language,cue", [("English", "sound or pause"), ("Vietnamese", "khoảng lặng")]
)
def test_brief_moment_without_knowledge_still_has_craft_guidance(language, cue):
    from app.application import intent_outline, moment_plan

    assert cue in moment_plan.GUIDE[language]
    assert "compatible gestures" in intent_outline.COMPACT


def test_writer_preserves_action_and_voice_when_shortening(writing):  # noqa: F811
    client, provider, project, _ = writing
    response, _ = generate(client, project)
    assert response.status_code == 200
    (request,) = provider.requests
    prompt = request.instructions.lower()
    for cue in (
        "keep every required action",
        "never infer kinship",
        "dramatize the outline",
        "separate action and dialogue blocks",
        "no speaker prefix",
    ):
        assert cue in prompt
    preview = response.json()
    assert preview["screenplay"] == project["screenplay"]
    url = f"/api/projects/{project['id']}"
    saved = client.put(url, json=adopt(preview, preview["screenplay_proposals"][-1]))
    assert saved.status_code == 200
    blocks = saved.json()["screenplay"]["scenes"][0]["blocks"]
    assert [(b["kind"], b["speaker"], b["text"]) for b in blocks] == [
        ("action", "", "Cha đặt phong thư kín lên bàn rồi lùi lại."),
        ("dialogue", "Con gái", "Không sao đâu cha ạ…"),
    ]


@pytest.mark.parametrize(
    "cast,action,speaker,line",
    [
        (
            "Hà, Minh",
            "Minh đang mặc áo khoác. Hà nhờ Minh trực thay.",
            "Hà",
            "Minh trực giúp ca này nhé?",
        ),
        ("Mẹ, Huy", "Mẹ kéo ghế mời Huy ăn cùng.", "Mẹ", "Ngồi ăn với mẹ đi con."),
    ],
)
def test_writer_uses_source_roles_without_injecting_family_examples(cast, action, speaker, line):
    from test_screenplay_composition import saved, write_scene
    from test_screenplay_writing import WritingProvider

    from app.api.schemas.screenplays import SceneWritingResult

    proposal = saved("quiet-open-ending")
    script = proposal.source_screenplay
    outline = script.source_outline
    script.scenes = script.scenes[:1]
    target = script.scenes[0]
    target.blocks = []
    target.heading = "Trong phòng"
    proposal.target_scene_id = target.id
    outline.scenes = outline.scenes[:1]
    source = outline.scenes[0]
    source.characters, source.action = cast, action
    source.viewer_intent = "Thấy sự ngập ngừng."
    outline.source.context.idea = action
    outline.source.context.constraints = ["Dừng trước câu trả lời."]
    outline.source.draft.title = "Trong phòng"
    outline.source.draft.logline = action
    outline.source.draft.sections = []
    proposal.instructions = "Viết cảnh ngắn."
    provider = WritingProvider()
    provider.output = SceneWritingResult(
        scene={
            "heading": target.heading,
            "blocks": [
                {"kind": "action", "text": action, "speaker": ""},
                {"kind": "dialogue", "text": line, "speaker": speaker},
            ],
        }
    )
    result = write_scene(proposal, provider)
    (request,) = provider.requests
    data = json.loads(request.input_text)
    assert data["source_scene"]["characters"] == cast
    assert data["source_scene"]["action"] == action
    assert "cha/bố" not in request.instructions
    assert "Chưa rõ vai vế thì gọi tên" in request.instructions
    assert [(b.speaker, b.text) for b in result.scene.blocks] == [("", action), (speaker, line)]

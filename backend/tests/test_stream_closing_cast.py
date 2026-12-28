"""Compare the final cast at the outline boundary, before any Writer request."""
import json
import unicodedata

import pytest
from test_draft_outline_status import pause
from test_draft_runs import begin, drafting  # noqa: F401
from app.api.routes import draft_runs
from test_scene_review_anchors import project_client, proposal  # noqa: F401
from test_stream_story_transition import CHOICE, CUE, ENTRY, IDEA, RULE, START, TURN

from app.application.ai_provider import ProviderMetadata, StructuredResult
from app.application.scene_count import SceneCountConflict
from app.application.scene_suggestions import suggest_scenes


class ReviewReached(Exception):
    pass


class Outline:
    metadata = ProviderMetadata("fake", "scene")

    def __init__(self, cast, speaker):
        self.cast = cast
        self.speaker = speaker
        self.calls = []

    def request_structured(self, request):
        self.calls.append(request.stage)
        if request.stage == "outline_cut_review":
            raise ReviewReached(json.loads(request.input_text))
        assert request.stage == "scene_generation"
        return StructuredResult(request.response_model(closing_speaker=self.speaker, scenes=[
            dict(title="Trên đường", characters="Huy", action=" ".join([START.split(". ", 1)[1], CHOICE, TURN])),
            dict(title="Trong bếp", characters=self.cast, action=ENTRY + " " + CUE.split(" “")[0]),
        ]), "draft")


def run(proposal, engine, rules):
    context = proposal.source_outline.source.context
    context.idea = IDEA
    context.constraints = rules
    before = context.model_dump()
    try:
        suggest_scenes(proposal, engine, draft_config={}, review_uncertain=True)
    finally:
        assert context.model_dump() == before


@pytest.mark.parametrize("cast", ["Huy, Mẹ", "Huy và Mẹ", "Mẹ và Huy", "Huy & Mẹ", "Huy and Mẹ",
                                  unicodedata.normalize("NFD", "Huy và Mẹ")])
def test_author_confirmed_cast_reaches_review_once(proposal, cast):
    engine = Outline(cast, "Mẹ")
    with pytest.raises(ReviewReached) as review:
        run(proposal, engine, [RULE])
    assert engine.calls == ["scene_generation", "outline_cut_review"]
    first, last = review.value.args[0]["scenes"]
    assert first["characters"] == "Huy" and first["action"].endswith(TURN)
    assert last["characters"] == ("Mẹ, Huy" if cast.startswith("Mẹ") else "Huy, Mẹ")
    assert last["action"] == ENTRY + " " + CUE.replace("nói “", "nói: “") + "."


@pytest.mark.parametrize("cast,speaker,rule,code", [
    ("Huy", "Mẹ", RULE, "speaker_cast"),
    ("Huy và Mẹ", "Lan", RULE, "speaker_cast"),
    ("Huy và Mẹ", "Huy", RULE, "speaker_cue"),
    ("Huy và Mẹ", "Mẹ", RULE.replace("chỉ có Huy và mẹ", "không thêm nhân vật"), "speaker_cast"),
    ("Huy và Mẹ", "Mẹ", RULE.replace("Huy và mẹ", "Huy và mẹ kế"), "speaker_cast"),
    ("Huy và Mẹ", "Mẹ", RULE.replace("chỉ có Huy và mẹ", "“chỉ có Huy và mẹ”"), "speaker_cast"),
    ("Huy và Mẹ", "Mẹ", RULE + " Chỉ có Huy và Lan.", "speaker_cast"),
    ("Huy và Mẹ", "Mẹ", RULE.replace("chỉ có", "không chỉ có"), "speaker_cast"),
    ("Huy và Mẹ", "Mẹ", RULE.replace("Huy và mẹ", "Huy và mẹ và Lan"), "speaker_cast"),
    ("Huy và Mẹ và Lan", "Mẹ", RULE, "speaker_cast"),
    ("Mẹ và Mẹ", "Mẹ", RULE, "speaker_cast"),
    ("Lan và Mẹ", "Mẹ", RULE, "speaker_cast"),
    ("Huy và Mẹ (V.O.)", "Mẹ", RULE, "speaker_cast"),
])
def test_uncertain_or_conflicting_cast_stays_blocked(proposal, cast, speaker, rule, code):
    engine = Outline(cast, speaker)
    with pytest.raises(SceneCountConflict) as error:
        run(proposal, engine, [rule])
    assert code in error.value.outline_hints["2"]
    assert set(engine.calls) == {"scene_generation"}


@pytest.mark.parametrize("cast,speaker", [
    ("Huy&Mẹ", "Mẹ"), ("Huy，Mẹ", "Mẹ"), ("Huy、Mẹ", "Mẹ"),
    ("Huy và Mẹ", "MẸ:"), ("Huy, Mẹ", " Mẹ : "), ("Huy, Mẹ", "Mẹ："),
    ("Huy và Mẹ", unicodedata.normalize("NFD", "MẸ:")),
])
def test_typography_only_for_the_exact_confirmed_pair(proposal, cast, speaker):
    engine = Outline(cast, speaker)
    with pytest.raises(ReviewReached) as review:
        run(proposal, engine, [RULE])
    assert engine.calls == ["scene_generation", "outline_cut_review"]
    last = review.value.args[0]["scenes"][-1]
    assert last["characters"] == "Huy, Mẹ"
    assert last["action"] == ENTRY + " " + CUE.replace("nói “", "nói: “") + "."


@pytest.mark.parametrize("cast,speaker", [
    ("Huy&Mẹ", "Bà"), ("Huy, Mẹ", "Mẹ (V.O.)"), ("Huy, Mẹ", "Mẹ::"),
    ("Huy, Mẹ", "Mẹ: Huy"), ("Huy, Mẹ", "Huy:"), ("Huy, Mẹ", "Mẹ và Huy"),
    ("Huy，Mẹ，Lan", "Mẹ"), ("Huy, Lan", "Mẹ:"), ("Huy, Mẹ, Mẹ", "Mẹ:"),
])
def test_punctuation_cannot_resolve_a_different_actor_or_cue(proposal, cast, speaker):
    engine = Outline(cast, speaker)
    with pytest.raises(SceneCountConflict):
        run(proposal, engine, [RULE])
    assert engine.calls == ["scene_generation", "scene_generation"]


def test_punctuation_requires_an_explicit_author_pair(proposal):
    with pytest.raises(SceneCountConflict):
        run(proposal, Outline("Huy&Mẹ", "Mẹ:"), [RULE.replace("chỉ có", "có")])


@pytest.mark.parametrize("cast,speaker,reason,label", [
    ("", "Mẹ", "empty_cast", "chưa có danh sách"),
    ("Huy và Mẹ", "  ", "empty_speaker", "chưa ghi người nói"),
    ("Huy và Mẹ (V.O.)", "Mẹ", "cast_format", "cách ghi"),
    ("Huy", "Mẹ", "not_listed", "không có trong"),
])
def test_final_refusal_explains_only_the_category(proposal, drafting, monkeypatch, cast, speaker, reason, label):
    engine = Outline(cast, speaker)
    with pytest.raises(SceneCountConflict) as failure:
        run(proposal, engine, [RULE])
    assert engine.calls == ["scene_generation", "scene_generation"]
    _, _, info, _ = pause(drafting, monkeypatch, failure.value)
    assert info["outline_speaker_issue"] == {"scene": 2, "code": "speaker_cast", "reason": reason}
    assert label in info["error"].lower()
    assert all(word not in info["error"] for word in ("Huy", "Mẹ", "V.O."))
    assert info["continue_block_reason"] == "outline_rejected" and not info["can_continue"]


@pytest.mark.parametrize("previous", [None, 1])
def test_draft_before_cast_policy_stays_readable_but_cannot_resume(drafting, previous):
    client, providers, project, _, url, body = begin(drafting)
    before = [len(p.requests) for p in providers]
    candidate = client.get(url + "/candidate").json()

    def before_policy(run):
        if previous is None:
            run["config"].pop("outline_cast_policy", None)
        else:
            run["config"]["outline_cast_policy"] = previous

    draft_runs.store().change(project["id"], body["request_id"], before_policy)
    assert client.get(url).json()["continue_block_reason"] == "configuration_changed"
    assert client.post(url + "/continue", json={"candidate_revision": candidate["revision"]}).status_code == 409
    assert client.get(url + "/candidate").json() == candidate
    assert [len(p.requests) for p in providers] == before

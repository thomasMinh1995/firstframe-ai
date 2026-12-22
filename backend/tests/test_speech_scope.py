"""Only explicit, scoped author choices condition a V2 scene or a revision."""
from uuid import uuid4

import pytest
from test_qwen_writing_profile import FLAG, PARENT, fixtures
from test_screenplay_composition import saved
from test_screenplay_writing import WritingProvider

from app.api.schemas.projects import AuthorAnswer, AuthorContext
from app.api.schemas.provenance import TextProvenance
from app.api.schemas.screenplays import BlockRevisionResult, SceneWritingResult, ScriptBlock
from app.application.ai_provider import MalformedProviderResponseError
from app.application.dataset import RecordingProvider
from app.application.screenplay_writing import write_scene
from app.application.workflow_tracing import TracedStoryProvider


def scenario(monkeypatch, idea, position=0, *, action="Lin waits.", language="en", constraint=""):
    monkeypatch.setenv(PARENT, "true")
    monkeypatch.setenv(FLAG, "true")
    provider = WritingProvider()
    fixtures(monkeypatch, [provider])
    proposal = saved()
    script = proposal.source_screenplay
    outline = script.source_outline
    proposal.target_scene_id = script.scenes[position].id
    proposal.target_language, proposal.instructions = language, ""
    script.provenance, outline.provenance, outline.source.draft_provenance = {}, {}, {}
    outline.source.context = AuthorContext(idea=idea, constraints=[constraint] if constraint else [],
                                           clarifications=[], pending_questions=[])
    for i, (scene, source) in enumerate(zip(script.scenes, outline.scenes, strict=True)):
        scene.blocks = []
        source.action, source.characters = action if i == position else "Lin waits.", "Lin, Ari"
        source.keep_or_avoid, source.staging_choices = "", {}
        outline.provenance[f"m2:{source.id}:action"] = TextProvenance(origin="author_input")
    return proposal, provider


def block(speaker="Lin", text="Wait here."):
    return {"kind": "dialogue" if speaker else "action", "speaker": speaker, "text": text}


def render(proposal, provider, blocks, ok=True):
    before = proposal.model_dump()
    if blocks:
        provider.output = SceneWritingResult(scene={"heading": "Hall", "blocks": blocks})
    wrapped = TracedStoryProvider(RecordingProvider(provider, None))
    if ok:
        assert write_scene(proposal, wrapped).status == "ready"
    else:
        with pytest.raises(MalformedProviderResponseError, match="silent|line|speaker"):
            write_scene(proposal, wrapped)
    assert proposal.model_dump() == before and len(provider.requests) == 1


@pytest.mark.parametrize("sep", [", ", ". "])
@pytest.mark.parametrize("prefix,rule", [
    ("Scene 1: Lin waits", "no dialogue."), ("Cảnh một: Ari đợi", "không có lời thoại."),
    ("Ari listens", "no one speaks."), ("Cả hai ngồi", "không ai nói."),
    ("Cảnh 1: Lin đứng", "cấm thoại."),
])
def test_silent_clause_after_action(monkeypatch, prefix, rule, sep):
    render(*scenario(monkeypatch, prefix + sep + rule), [block()], False)


@pytest.mark.parametrize("text", [
    "If Lin stays, no dialogue.", "Ví dụ, không thoại.", "Lin waits, no dialogue?",
    "Không bắt buộc có lời thoại.", "Dialogue is optional.", "No dialogue is required.",
    'Ari reads a sign, “No dialogue.”', 'Tên phim là “Không thoại”.',
    "Scene 2: Lin waits, no dialogue.", "Scene 1: Lin waits, scene 2: no dialogue.",
    "Nếu mưa, không thoại.", "Lin says “Is it true, no dialogue?”",
])
def test_controls_and_other_scopes(monkeypatch, text):
    render(*scenario(monkeypatch, text), [block()])


@pytest.mark.parametrize("origin", ["idea", "outline", "constraint", "answer", "instructions"])
@pytest.mark.parametrize("lines,ok", [
    ([block()], True), ([block("Ari")], False), ([block("Lin", "Wait here!")], False),
    ([block(), block()], False), ([block("", 'Lin says “Wait here.”')], False),
])
def test_exact_words_role_and_kind(monkeypatch, origin, lines, ok):
    line = 'Lin says exactly “Wait here.”'
    proposal, provider = scenario(monkeypatch, "Scene 1: " + line if origin == "idea" else "Lin waits.",
        action=line if origin == "outline" else "Lin waits.",
        constraint="Scene 1: " + line if origin == "constraint" else "")
    if origin == "instructions":
        proposal.instructions = line
    if origin == "answer":
        context = proposal.source_screenplay.source_outline.source.context
        context.clarifications = [AuthorAnswer(question="Words?", answer="Cảnh 1: Lin nói nguyên văn “Wait here.”")]
    render(proposal, provider, lines, ok)


@pytest.mark.parametrize("index,change,ok", [
    (0, block("Lin", "Changed."), False), (0, block("Ari"), False),
    (1, block(), False), (1, block("", "Ari waits."), True),
])
def test_revision_checks_affected_line_against_rest_of_scene(monkeypatch, index, change, ok):
    proposal, provider = scenario(monkeypatch, 'Scene 1: Lin says exactly "Wait here."')
    target = proposal.source_screenplay.scenes[0]
    target.blocks = [ScriptBlock(id=str(uuid4()), **b) for b in [block(), block("", "Lin sits.")]]
    b = target.blocks[index]
    proposal.scope, proposal.block_ids = "blocks", [b.id]
    provider.output = BlockRevisionResult(replacements=[{
        "block_id": b.id, "expected": b.model_dump(exclude={"id"}), "replacement": change,
    }])
    render(proposal, provider, [], ok)


def test_numbered_line_cannot_move_or_leak_to_another_scene(monkeypatch):
    source = 'Scene 2: Lin must say exactly “Wait here.”'
    render(*scenario(monkeypatch, source), [block("", "Lin waits.")])
    render(*scenario(monkeypatch, source), [block()], False)
    render(*scenario(monkeypatch, source, 1), [block()])


def test_unassigned_line_and_title_do_not_become_mandatory_in_every_scene(monkeypatch):
    render(*scenario(monkeypatch, 'Lin says exactly “Wait here.”'), [block("", "Lin waits.")])
    render(*scenario(monkeypatch, 'Scene 1: The title is “Wait here.”'), [block("Ari")])


@pytest.mark.parametrize("option", ["off", "foreign", "unknown_digest"])
def test_ineligible_commands_keep_v1(monkeypatch, option):
    p, provider = scenario(monkeypatch, "The room is dark, no dialogue.")
    if option == "off":
        monkeypatch.setenv(FLAG, "false")
    if option == "foreign":
        provider.local_ollama = False
    if option == "unknown_digest":
        provider.local_model_digest = lambda: None
    render(p, provider, [block()])

@pytest.mark.parametrize("source", ["Scene 1: Lin waits, scene 2: no dialogue.",
                                    "Cảnh một: Lin chờ, cảnh hai: không thoại."])
def test_mid_sentence_heading_activates_the_next_scope(monkeypatch, source):
    render(*scenario(monkeypatch, source, 1), [block()], False)


def test_a_silent_scene_allows_an_action_and_does_not_prevent_later_speech(monkeypatch):
    silence = "Scene 1: Lin waits, no dialogue."
    render(*scenario(monkeypatch, silence), [block("", "Lin waits.")])
    render(*scenario(monkeypatch, silence, 1), [block()])


def test_unused_title_unconfirmed_instruction_and_fake_quote(monkeypatch):
    p, provider = scenario(monkeypatch, "Lin waits.", action="Rain falls, no dialogue.")
    outline = p.source_screenplay.source_outline
    outline.provenance = {}
    outline.scenes[0].title = "No dialogue."
    outline.provenance[f"m2:{outline.scenes[0].id}:title"] = TextProvenance(origin="author_input")
    render(p, provider, [block()])


def test_question_with_a_quoted_comma_keeps_the_raw_punctuation(monkeypatch):
    source = 'Scene one: Lin says exactly “Rain, again?”'
    render(*scenario(monkeypatch, source), [block("Lin", "Rain, again?")])
    render(*scenario(monkeypatch, source), [block("Lin", "Rain again?")], False)


def test_original_requirement_uses_the_scene_where_the_outline_quotes_it(monkeypatch):
    p, provider = scenario(monkeypatch, 'Lin says exactly "Wait here."', action='Lin says "Wait here."')
    render(p, provider, [block("", "Lin sits.")], False)


def test_two_lines_bound_separately_in_one_clause(monkeypatch):
    text = 'Scene 1: Lin says exactly "Wait here.", then Ari replies verbatim "Why?"'
    render(*scenario(monkeypatch, text), [block(), block("Lin", "Why?")], False)
    render(*scenario(monkeypatch, text), [block(), block("Ari", "Why?")])


@pytest.mark.parametrize("text", ["No dialogue.", "Lin waits, no dialogue."])
def test_ai_context_alone_does_not_create_silence(monkeypatch, text):
    p, provider = scenario(monkeypatch, "Rain falls.", action=text)
    outline = p.source_screenplay.source_outline
    outline.provenance[f"m2:{outline.scenes[0].id}:action"] = TextProvenance(origin="ai_proposal")
    render(p, provider, [block()])


def test_draft_reuses_validated_profile_and_does_not_upgrade_a_mixed_command(monkeypatch):
    from dataclasses import asdict

    from app.application.writing_profile import select

    p, provider = scenario(monkeypatch, "Lights fade, no dialogue.")
    config = {"qwen_writing": asdict(select([provider], bilingual=True))}
    provider.local_model_digest = lambda: pytest.fail("unexpected model probe")
    provider.output = SceneWritingResult(scene={"heading": "Hall", "blocks": [block()]})
    assert write_scene(p, provider, draft_config={}).status == "ready"
    with pytest.raises(MalformedProviderResponseError, match="silent"):
        write_scene(p, provider, draft_config=config)
    assert len(provider.requests) == 2


@pytest.mark.parametrize("replace,ok", [(block(), False), (block("", "Lin waits."), True)])
def test_silent_revision_checks_only_new_speech(monkeypatch, replace, ok):
    p, provider = scenario(monkeypatch, "Rain falls, no dialogue.")
    target = p.source_screenplay.scenes[0]
    old = block("", "Ari waits.")
    target.blocks = [ScriptBlock(id=str(uuid4()), **b) for b in [old, block("Ari")]]
    key = target.blocks[0].id
    p.scope, p.block_ids = "blocks", [key]
    provider.output = BlockRevisionResult(replacements=[{
        "block_id": key, "expected": old, "replacement": replace,
    }])
    render(p, provider, [], ok)


@pytest.mark.parametrize("position,name", [(0, "Lin"), (1, "Ari")])
def test_same_words_can_be_locked_for_different_people_in_different_scenes(monkeypatch, position, name):
    text = 'Scene 1: Lin says exactly "Wait here.". Scene 2: Ari says exactly "Wait here."'
    render(*scenario(monkeypatch, text, position), [block(name)])


@pytest.mark.parametrize("instruction,ok", [
    ("Diễn bằng hành động, không lời thoại.", False),
    ("If necessary, no dialogue.", True),
    ("Scene 2: No dialogue.", True),
])
def test_commands_have_their_own_scope(monkeypatch, instruction, ok):
    p, provider = scenario(monkeypatch, "Rain falls.")
    p.instructions = instruction
    render(p, provider, [block()], ok)


@pytest.mark.parametrize("text", ["If it rains, scene 2: no dialogue.",
                                   "Cảnh 1: Không thoại, cảnh 2: Ari nói được không?"])
def test_a_mid_sentence_heading_keeps_the_whole_condition_or_question(monkeypatch, text):
    for pos in (0, 1):
        render(*scenario(monkeypatch, text, pos), [block()])


def test_critic_text_is_context_only_even_when_it_mentions_silence(monkeypatch):
    p, provider = scenario(monkeypatch, "Rain falls.")
    p.instructions = "Shorten.\nCritic note.\nNo dialogue."
    provider.output = SceneWritingResult(scene={"heading": "Hall", "blocks": [block()]})
    result = write_scene(p, provider, author_instructions="Shorten.")
    assert result.status == "ready" and len(provider.requests) == 1
    with pytest.raises(MalformedProviderResponseError, match="silent"):
        write_scene(p, provider, author_instructions="Shorten, no dialogue.")

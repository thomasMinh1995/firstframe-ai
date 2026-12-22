import unicodedata
from dataclasses import FrozenInstanceError
from uuid import uuid4

import pytest
from test_screenplay_composition import saved

from app.api.schemas.projects import AuthorContext
from app.api.schemas.provenance import TextProvenance
from app.api.schemas.screenplays import ScriptBlock


def context(idea, *constraints):
    return AuthorContext(
        idea=idea,
        constraints=list(constraints),
        clarifications=[
            {"question": "No dialogue?", "answer": "  "},
            {"question": "Who?", "answer": "Lena.", "input_index": 4},
        ],
        pending_questions=[{"question": "Start now?", "input_index": 2}],
    )


def evidence():
    from app.application import author_evidence

    return author_evidence


def test_original_spans_do_not_drift_or_merge_repeated_text():
    line = unicodedata.normalize("NFD", "Uyên nói nguyên văn “Đợi. Ở đây!”")
    source = f"  {line}. {line}. "
    ctx = context(source)
    before = ctx.model_dump()
    first, second, answer = evidence().from_context(ctx)
    assert first.text == second.text == line + "."
    assert first.start == 2 and second.start == source.rindex(line)
    assert first.key == "uyên nói nguyên văn “đợi. ở đây!”." and first.quotes == (
        line.split("“")[1][:-1],
    )
    assert answer.source_ref == "answer:4" and answer.text == "Lena."
    assert first.original(source) == first.text and second.original(source) == second.text
    assert before == ctx.model_dump()
    ctx.idea += " More."
    with pytest.raises(ValueError):
        first.original(ctx.idea)
    with pytest.raises(FrozenInstanceError):
        first.scene = 8


def test_scope_and_questions_do_not_convert_possibilities_into_rules():
    ctx = context(
        "Cảnh một: Tâm đặt vé. Nếu Tâm mở cửa, thì sao? Scene 2: No dialogue.",
        "Scene one: Tâm chưa mở cửa.",
        "Scene 2: Tâm opens the door.",
    )
    rules = evidence().from_context(ctx)
    assert [r.scene for r in rules] == [1, 1, 2, 1, 2, None]
    assert rules[1].uncertain and not rules[2].uncertain
    assert (rules[0].actor, rules[0].verb, rules[0].prop) == ("tâm", "đặt", "vé")
    assert rules[3].polarity == "not_yet"
    assert rules[4].polarity == "affirmative"
    assert [r.text for r in evidence().relevant(rules, 1)] == [
        "No dialogue.",
        "Tâm opens the door.",
        "Lena.",
    ]


def test_conflicting_choices_remain_distinct_and_ambiguous_subjects_are_not_guessed():
    rules = evidence().from_context(
        context("He opens the door.", "Kim does not open the door.", "Kim opens the door.")
    )
    assert rules[0].actor is None
    assert rules[1].actor == rules[2].actor == "kim"
    assert rules[1].polarity == "forbidden" and rules[2].polarity == "affirmative"
    assert rules[1].source_ref != rules[2].source_ref


def test_decomposed_scene_heading_before_verbatim_text_and_large_number():
    root = unicodedata.normalize("NFD", "Cảnh một: Kim đưa vé cho Ca hai lần.")
    text = root + " Scene 999: No dialogue."
    first, other, _ = evidence().from_context(context(text))
    assert first.original(text) == root.split(": ")[1]
    assert (first.scene, first.actor, first.verb, first.prop, first.recipient, first.count) == (
        1,
        "kim",
        "đưa",
        "vé",
        "ca",
        2,
    )
    assert other.uncertain and other not in evidence().relevant([other], 0)


def test_unclear_heading_or_out_of_range_never_becomes_a_global_rule():
    alone, large, _ = evidence().from_context(
        context("Cảnh một mình giữa phố.", f"Cảnh {'8' * 5000}: Không thoại.")
    )
    assert alone.scene is None and alone.text.startswith("Cảnh một mình")
    assert large.uncertain and not evidence().relevant([large], 0)


@pytest.mark.parametrize(
    "line,polarity",
    [
        ("She is still undecided whether to speak.", "open"),
        ("Đức chưa lên xe.", "not_yet"),
        ("No dialogue.", "forbidden"),
        ("Kim hands Lin the key.", "affirmative"),
    ],
)
def test_distinct_polarities(line, polarity):
    first, _ = evidence().from_context(context(line))
    assert first.polarity == polarity
    if "hands" in line:
        assert (first.recipient, first.prop) == ("lin", "the key")


def test_provenance_and_block_scope_stay_bound_to_the_frozen_source():
    script = saved().source_screenplay
    outline = script.source_outline
    plan = outline.source
    plan.context = context("The rain stops.")
    plan.draft.logline = plan.context.idea
    plan.draft_provenance = {"logline": TextProvenance(origin="ai_proposal")}
    scene = outline.scenes[0]
    scene.action = "A bell rings."
    key = f"m2:{scene.id}:action"
    outline.provenance = {}
    block = ScriptBlock(id=str(uuid4()), kind="dialogue", text="Scene 3: Run!", speaker="Kim")
    script.scenes[0].blocks = [block]
    block_ref = f"block:{block.id}:text"
    script.provenance = {block_ref: TextProvenance(origin="author_input")}
    before = script.model_dump()
    rules = evidence().from_screenplay(script)
    assert [r.source_ref for r in rules] == ["idea", "answer:4", block_ref]
    assert rules[-1].scene == 1 and rules[-1].blocks == (block.id,)
    assert rules[-1].uncertain  # Actual words spoken are not instructions.
    assert script.model_dump() == before
    plan.draft_provenance["logline"].author_confirmed = True
    outline.provenance[key] = TextProvenance(origin="author_input")
    active = evidence().from_screenplay(
        script, instructions="Shorten.", position=0, blocks=[block.id]
    )
    assert [r.source_ref for r in active] == [
        "idea",
        "answer:4",
        "logline",
        key,
        block_ref,
        "instructions",
    ]
    assert active[0].text == active[2].text
    assert active[-1].blocks == (block.id,) and active[-1].scene == active[-3].scene == 1
    plan.response_language = "en"
    assert (
        evidence().from_screenplay(script, instructions="Shorten.", position=0, blocks=[block.id])
        == active
    )
    assert block_ref not in {r.source_ref for r in evidence().relevant(active, 0, ["elsewhere"])}
    assert key not in {r.source_ref for r in evidence().relevant(active, 1)}

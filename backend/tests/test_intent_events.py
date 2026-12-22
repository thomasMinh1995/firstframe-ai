"""Detect supported conflicts, preserve extracts and abstain on weak evidence."""
import pytest
from test_speech_scope import block, scenario

from app.api.schemas.projects import AuthorAnswer
from app.api.schemas.screenplays import SceneWritingResult, ScriptBlock
from app.application.ai_provider import MalformedProviderResponseError
from app.application.author_evidence import passages
from app.application.screenplay_writing import write_scene


def compare(source, target, **kwargs):
    from app.application.intent_events import evaluate

    return evaluate(tuple(passages("idea", source)), tuple(passages("action", target)), **kwargs)


@pytest.mark.parametrize("source,target", [
    ("Li đưa vé cho Sol một lần.", "Li hands the ticket to Sol twice."),
    ("Li gives Sol the key.", "Sol trao chìa khóa cho Li."),
    ("Sol mời Li.", "Li invites Sol."),
    ("Li gives Sol the key.", "Li hands Sol the letter."),
    ("Li gives Sol the key.", "Li gives Ren the key."),
    ("Li puts the book on the table.", "Sol đặt sách lên bàn."),
    ("Li opens the box. Sol takes the key.", "Sol lấy chìa khóa. Li mở hộp."),
    ("Li chưa nhảy.", "Li jumps."), ("Li must not jump.", "Li nhảy."),
    ("Li does not open the door.", "Li mở cửa."),
    ("Li đóng hộp.", "Li does not close the box."),
    ("Li chưa quyết định đi hay ở.", "Li decides to leave."),
    ("Li chưa quyết định đi hay ở.", "Li chooses to stay."),
    ("Li has not decided whether to leave.", "Li quyết định đi."),
    ("Li is undecided whether to leave or stay.", "Li quyết định ở lại."),
    ("Do not turn on the radio.", "Li bật đài."),
    ("Đồng hồ không chạy.", "The clock starts ticking."),
    ("The radio must not play.", "Chiếc đài phát nhạc."),
    ("Scene 2: Li gives Sol the key.", "Cảnh 1: Li trao chìa khóa cho Sol."),
])
def test_explicit_conflict_has_both_raw_spans(source, target):
    conflict = compare(source, target).conflict
    assert conflict and conflict.source.original(source) and conflict.target.original(target)
    assert conflict.source.source_ref == "idea" and conflict.target.source_ref == "action"


@pytest.mark.parametrize("source,target", [
    ("Li gives Sol the key.", "Li trao chìa khóa cho Sol."),
    ("Li gives Sol the key twice.", "Li hands the key to Sol. Li hands the key to Sol."),
    ("Li gives Sol the key. Sol gives Li the key.", "Li gives Sol the key. Sol gives Li the key."),
    ("Li opens the box.", "Li opens the box. Li opens the door."),
    ("Li does not jump.", "Lin jumps."),
    ("Li does not jump.", "Sol jumps."),
    ("Li does not jump.", "Li does not jump."),
    ("Li does not jump.", 'Sol reads “Li jumps.”'),
    ("Li does not jump.", "If Li jumps, Sol waits."),
    ("Li does not jump.", "Li jumps?"),
    ("Li does not jump.", "Li nhớ lời dặn không nhảy."),
    ("Li does not jump.", "He jumps."),
    ("Li has not decided whether to leave.", "Li has not decided whether to leave."),
    ("Li chưa quyết định đi hay ở.", "Li stays silent."),
    ("Li decides to stay.", "Li stays."),
    ("Li không bật đài.", "Chiếc đài không phát nhạc."),
    ("Cảnh 1: Li chưa nhảy.", "Scene 2: Li jumps."),
    ("Nếu Li mở hộp, Sol sẽ đi.", "Sol opens the box."),
    ('Tiêu đề là “Cấm nhảy”.', "Li jumps."),
])
def test_distinct_names_mentions_and_other_scopes(source, target):
    assert not compare(source, target).conflict


def test_unknown_is_separate_from_confirmed_and_conflicting():
    assert compare("Li invites Sol.", "She nods.").uncertain
    assert not compare("Li invites Sol.", "Li mời Sol.").uncertain


def test_transfer_across_two_scenes_and_independent_recaps():
    source = "Li hands the letter to Sol once."
    action = "Li gives Sol the letter."
    assert compare(source, f"Scene 1: {action} Scene 2: {action}").conflict
    assert not compare(source, action).conflict
    from app.application.intent_events import evaluate

    recaps = [p for ref in ["idea", "logline", "section:0:content"] for p in passages(ref, source)]
    assert evaluate(recaps, passages("action", action + " " + action)).conflict
    assert not evaluate(recaps, passages("action", action)).conflict


@pytest.mark.parametrize("where", ["idea", "answer", "constraint", "instruction"])
def test_writer_reads_each_author_source_only_on_v2(monkeypatch, where):
    rule = "Li chưa nhảy."
    p, provider = scenario(monkeypatch, rule if where == "idea" else "Li waits.",
                           constraint=rule if where == "constraint" else "")
    source = p.source_screenplay.source_outline
    source.scenes[0].characters = "Li, Sol"
    if where == "answer":
        source.source.context.clarifications = [AuthorAnswer(question="Ending?", answer=rule)]
    if where == "instruction":
        p.instructions = rule
    provider.output = SceneWritingResult(scene={"heading": "Hall", "blocks": [block("", "Li jumps.")]})
    with pytest.raises(MalformedProviderResponseError, match="action"):
        write_scene(p, provider)
    assert len(provider.requests) == 1


def test_writer_catches_a_second_transfer_in_another_scene(monkeypatch):
    from uuid import uuid4

    source = "Lin hands Ari the ticket once."
    p, provider = scenario(monkeypatch, source, 1)
    before = p.source_screenplay.scenes[0]
    action = block("", "Lin gives the ticket to Ari.")
    before.blocks = [ScriptBlock(id=str(uuid4()), **action)]
    provider.output = SceneWritingResult(scene={"heading": "Hall", "blocks": [action]})
    with pytest.raises(MalformedProviderResponseError, match="action"):
        write_scene(p, provider)
    monkeypatch.setenv("FIRSTFRAME_QWEN_WRITING_V2", "false")
    assert write_scene(p, provider).status == "ready"


@pytest.mark.parametrize("source,target", [
    ("Li chưa nhảy.", "Li jumps into the pool."),
    ("Li has not jumped yet.", "Li nhảy xuống."),
    ("Cấm bật đài.", "Li turns on the radio."),
    ("Li hands over the ticket to Sol.", "Li đưa cho Sol chiếc vé hai lần."),
    ("Li gives Sol the key.", "Sol hands the key back to Li."),
    ("Li không được mở cửa.", "Li opens the door slowly."),
    ("The clock must not run.", "Đồng hồ chạy lại."),
])
def test_bounded_variants(source, target):
    assert compare(source, target).conflict


def test_an_unrelated_change_does_not_inherit_a_previous_violation():
    from app.application.intent_events import evaluate

    rules = tuple(passages("idea", "Li must not jump."))
    old, new = passages("old", "Li jumps."), passages("new", "Sol opens a box.")
    assert not evaluate(rules, [*old, *new], changed={"new"}).conflict


def test_separate_props_unresolved_people_and_partial_coverage():
    assert not compare("Li gives the blue key to Sol.", "Li gives a different key to Sol.").conflict
    assert not compare("Li invites Sol.", "She invites Li.").conflict
    assert compare("Li opens the door. Sol invites Li.", "Li mở cửa.").uncertain
    assert compare("Li puts the book on the table.", "Li puts the book on the table. A shadow.").uncertain


@pytest.mark.parametrize("source,target", [
    ("Cut before Li jumps.", "Li jumps."),
    ("Kết khi Li chưa quyết định đi hay ở.", "Li stays."),
    ("Li mở hộp trước khi Sol lấy thư.", "Sol takes the letter. Li opens the box."),
    ("Sol takes the key after Li opens the box.", "Sol takes the key. Li opens the box."),
])
def test_explicit_timing_and_cuts(source, target):
    assert compare(source, target).conflict


def test_the_same_action_can_be_required_in_two_distinct_scenes():
    source = "Scene 1: Li takes the bag. Scene 2: Li takes the bag."
    assert not compare(source, source).conflict


def test_no_conflict_without_an_unambiguous_source_name():
    assert not compare("She gives Sol the key.", "Ren gives the key to Sol.").conflict
    assert not compare("Li must not jump.", "Sol waits before Li jumps.").conflict


def test_a_scene_goal_does_not_double_the_approved_transfer():
    from app.application.intent_events import evaluate

    text = "Li gives Sol the key."
    sources = [p for key in ("m2:one:action", "m2:one:goal") for p in passages(key, text, scene=1)]
    result = evaluate(sources, passages("written", text + " " + text, scene=1))
    assert result.conflict and result.conflict.reason == "repeat"


def test_different_scopes_do_not_dilute_a_prohibition():
    source = "Scene 1: Li does not open the door. Scene 2: Li opens the door."
    assert compare(source, "Scene 1: Li opens the door.").conflict
    assert not compare(source, "Scene 2: Li opens the door.").conflict


@pytest.mark.parametrize("source,target,ok", [
    ("Li opens the box.", "Li đóng hộp.", False),
    ("Li đóng cửa.", "Li opens the door.", False),
    ("Li opens the box.", "Li mở hộp. Li đóng hộp.", True),
    ("Li opens the box.", "Li closes a window.", True),
    ("Li opens the box.", "Sol closes the box.", True),
])
def test_opposite_action_only_when_it_replaces_the_required_one(source, target, ok):
    assert bool(compare(source, target).conflict) != ok

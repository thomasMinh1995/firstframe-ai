"""Use identical openings and vary just the last visible action or speaker."""
import json
from copy import deepcopy

import pytest
from test_generate_workflow import FakeProvider
from test_qwen_writing_profile import FLAG, PARENT, fixtures

from app.application.ai_provider import MalformedProviderResponseError
from app.application.review_failure import critic_error_code
from app.application.revision_review import review_context
from app.application.workflow import create_story_generation_service

OPEN = "Li takes the ticket."
STOP = "Cut before Li jumps."
START = OPEN + " " + STOP
BAD = "Li jumps."
GOOD = "Li has not jumped yet."
WORDS = 'Li must say “Wait.”'
VOICE = 'Sol says “Wait.”'


def review(monkeypatch, end, *, idea=START, extra=(), focus=False, swap=False, change=None, fail=None, v2=True,
           candidate=False):
    if not candidate:
        monkeypatch.setattr("app.application.writing_profile.CANDIDATES", {})  # isolated PR18 arm
    monkeypatch.setenv(PARENT, "true")
    monkeypatch.setenv(FLAG, str(v2).lower())
    draft = {"title": "Wait", "logline": "Two friends wait.", "sections": [
        {"title": "Beginning", "content": OPEN},
        {"title": "Middle", "content": "Sol looks at the door."},
        {"title": "Ending", "content": end}]}
    previous = deepcopy(draft) if focus else None
    if focus:
        previous["sections"][0]["content"] = "Li waits."
    author = {"idea": idea, "constraints": list(extra), "clarifications": []}
    ctx = review_context(draft, previous, author, False)
    if swap:
        ctx["cards"].reverse()
    snapshot, seen, outputs = deepcopy(ctx), [], []
    p = FakeProvider()
    fixtures(monkeypatch, [p])
    respond = p.request_structured

    def send(req):
        data = json.loads(req.input_text.split("Card review context (JSON data):\n")[1])
        seen.append(data)
        result = respond(req)
        raw = result.output
        if change:
            change(raw.reviews[0], raw.decision_checks, data)
        outputs.append((raw, raw.model_dump_json()))
        return result

    p.request_structured = send
    try:
        result = create_story_generation_service(p).review(idea, "Wait", "", (), "{}", "en", ctx)
    except MalformedProviderResponseError as error:
        assert fail and critic_error_code(error) == fail
    else:
        assert not fail, "An invalid or ungrounded verdict was published"
        return result, seen[0]
    finally:
        assert len(seen) == len(outputs) == 1 and ctx == snapshot
        assert outputs[0][0].model_dump_json() == outputs[0][1]


@pytest.mark.parametrize("swap", [True, False])
def test_same_opening_cannot_clear_a_different_ending(monkeypatch, swap):
    result, data = review(monkeypatch, GOOD, swap=swap)
    assert result.passed and not result.revision_notes
    refs = data["story_evidence"]
    assert {r["card_id"] for r in refs} >= {"section-0", "section-1", "section-2"}
    assert {r["decision_id"] for r in refs} == {"idea"}
    assert any(r["source"] == STOP and r["card_id"] == "section-2" for r in refs)
    review(monkeypatch, BAD, swap=swap, fail="invalid_decision")


def report(quote, suggestion):
    def change(item, checks, data):
        item.card_id, item.decision_id = "section-2", "idea"
        item.comparison, item.suggestion = "mismatch", suggestion
        item.observation = "The last action contradicts the chosen ending."
        selected = checks[0]
        selected.draft_comparison, selected.draft_quote, selected.card_ids = "mismatch", quote, ["section-2"]
        for row in checks:
            row.suggestion_comparison = "aligned"
            for evidence in getattr(row, "beats", ()):
                target = next(r for r in data["story_evidence"] if r["id"] == evidence.evidence_id)
                if target["card_id"] == item.card_id and row is selected:
                    evidence.comparison = "mismatch"
    return change


@pytest.mark.parametrize("idea,quote,fix", [
    (START, BAD, "Remove the jump."), (WORDS, VOICE, "Restore the original speaker."),
    ("Li gives Sol the ticket.", "Sol gives Li the ticket.", "Restore the original roles."),
])
def test_publish_one_grounded_violation(monkeypatch, idea, quote, fix):
    result, _ = review(monkeypatch, quote, idea=idea, change=report(quote, fix))
    assert result.passed is False
    note, = result.revision_notes
    assert note.decision_id == "idea" and note.targets[0].quote == quote and note.suggestion == fix
    review(monkeypatch, quote, idea=idea, change=report(OPEN, fix), fail="invalid_quote")


def test_speaker_and_a_harmful_fix_are_checked_before_publication(monkeypatch):
    review(monkeypatch, VOICE, idea=WORDS, fail="invalid_decision")
    review(monkeypatch, VOICE, idea=WORDS, change=report("Wait.", "Restore the speaker."), fail="invalid_quote")
    review(monkeypatch, BAD, extra=("Sol must not jump.",),
           change=report(BAD, "Sol jumps."), fail="unsafe_suggestion")


@pytest.mark.parametrize("idea,line", [
    ('Câu thoại cuối là “Mẹ đi à?”. Cắt ngay sau câu này.', 'Li hỏi “Mẹ đi à?”.'),
    ('Li must say “Wait.” Cut immediately after this line.', 'Li says “Wait.”'),
])
def test_a_locked_last_line_does_not_license_the_next_action(monkeypatch, idea, line):
    assert review(monkeypatch, line, idea=idea)[0].passed
    review(monkeypatch, line + " Sol nhảy.", idea=idea, fail="invalid_decision")
    review(monkeypatch, line.removesuffix(".") + " then Li leaves.", idea=idea, fail="invalid_decision")


def test_attribution_after_the_last_quote_is_not_an_extra_action(monkeypatch):
    source = WORDS + " Cut immediately after this line."
    assert review(monkeypatch, '“Wait.” Li says.', idea=source)[0].passed
    review(monkeypatch, '“Wait.” Sol says.', idea=source, fail="invalid_decision")
    review(monkeypatch, BAD, extra=("No dialogue.",), change=report(BAD, '“Wait.” Li says.'), fail="unsafe_suggestion")


def test_shared_line_does_not_force_one_speaker(monkeypatch):
    assert review(monkeypatch, VOICE, idea=WORDS, extra=('Sol must say “Wait.”',))[0].passed
    review(monkeypatch, 'Bo says “Wait.”', idea=WORDS, extra=('Sol must say “Wait.”',), fail="invalid_decision")


@pytest.mark.parametrize("suggestion", ["Show Li jumps.", "Replace it with “Li jumps.”", "‘Li jumps.’"])
def test_suggested_replacement_does_not_bypass_a_prohibition(monkeypatch, suggestion):
    review(monkeypatch, BAD, change=report(BAD, suggestion), fail="unsafe_suggestion")


def test_same_parent_cannot_trade_one_violation_for_another(monkeypatch):
    review(monkeypatch, BAD, change=report(BAD, "Instead, Li jumps."), fail="unsafe_suggestion")
    review(monkeypatch, BAD, extra=(WORDS,), change=report(BAD, VOICE), fail="unsafe_suggestion")


def test_keeps_uncertainty_and_a_single_note(monkeypatch):
    def unsure(item, checks, data):
        item.comparison = checks[0].draft_comparison = "uncertain"
        if hasattr(checks[0], "beats"):
            checks[0].beats[0].comparison = "uncertain"
    result, _ = review(monkeypatch, GOOD, change=unsure)
    assert result.passed is None and len(result.revision_notes) == 1


@pytest.mark.parametrize("flaw", ["missing", "duplicate", "ambiguous", "wrong_parent"])
def test_no_false_approval_for_incomplete_or_unclear_evidence(monkeypatch, flaw):
    def change(item, checks, data):
        if not hasattr(checks[0], "beats"):
            return
        pieces = checks[0].beats
        if flaw == "missing":
            pieces.pop()
        if flaw == "duplicate":
            pieces[1] = pieces[0]
        if flaw == "ambiguous":
            pieces[-1].comparison = "uncertain"
        if flaw == "wrong_parent":
            checks[1].beats.append(pieces.pop())
    review(monkeypatch, GOOD, extra=("No dialogue.",), change=change, fail="invalid_decision")


def test_a_new_opening_does_not_resend_an_out_of_scope_ending(monkeypatch):
    _, data = review(monkeypatch, BAD + " An unseen marker.", focus=True)
    assert data["focus_card_ids"] == ["section-0"]
    assert "section-2" not in json.dumps(data) and "unseen marker" not in str(data)
    assert {r["card_id"] for r in data["story_evidence"]} <= {"section-0", "section-1"}
    assert not any(STOP in r["source"] for r in data["story_evidence"])


def test_old_critic_remains_unchanged(monkeypatch):
    result, data = review(monkeypatch, BAD, v2=False)
    assert result.passed is True and "story_evidence" not in data


def test_first_review_covers_three_parts_even_for_just_a_cut(monkeypatch):
    _, data = review(monkeypatch, GOOD, idea=STOP)
    assert {r["card_id"] for r in data["story_evidence"]} == {"section-0", "section-1", "section-2"}


def test_unsupported_question_does_not_pass_as_a_verified_choice(monkeypatch):
    review(monkeypatch, GOOD, idea="Could Li wait?", fail="invalid_decision")


@pytest.mark.parametrize("fix", ['Li says “Wait.” Then Li leaves.', 'Li says “Wait.” Sol jumps.'])
def test_restore_speaker_but_do_not_cross_the_last_line(monkeypatch, fix):
    review(monkeypatch, VOICE, idea=WORDS + " Cut immediately after this line.",
           change=report(VOICE, fix), fail="unsafe_suggestion")


@pytest.mark.parametrize("idea,ending", [(START, GOOD), ("Li gives Sol the ticket.", "Li gives Sol the ticket.")])
def test_reject_a_false_mismatch_for_a_verified_event(monkeypatch, idea, ending):
    review(monkeypatch, ending, idea=idea, change=report(ending, "Restore the action."), fail="invalid_decision")


@pytest.mark.parametrize("swap", [False, True])
def test_full_card_candidate_keeps_local_guards(monkeypatch, swap):
    result, data = review(monkeypatch, GOOD, swap=swap, candidate=True)
    assert result.passed and "story_evidence" not in data
    review(monkeypatch, BAD, swap=swap, fail="invalid_decision", candidate=True)
    review(monkeypatch, BAD, swap=swap, change=report(BAD, "Show Li jumps."),
           fail="unsafe_suggestion", candidate=True)

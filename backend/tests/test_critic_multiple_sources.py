"""Three visible sources, one edit priority, no guessed links."""
import json

import httpx
import pytest
import test_recover_plan_review as recovery
from pydantic import ValidationError
from test_critic_source_cards import by_role
from test_draft_runs import drafting, project_client  # noqa: F401
from test_gemini_feedback_references import evaluate

from app.api.schemas.story import RevisionNoteResponse
from app.application.review_failure import ReviewEvidenceError


def triple(note, row, idea, main, first, second):
    note["observation"] = f'Thứ tự sai khi thẻ {main} (“Mai mở hộp lần nữa”) đứng sau các thẻ {first} và {second}.'
    row.update(supporting_card_ids=[second, first, main], draft_reason=f"Thẻ {main} lặp thao tác.")


@pytest.mark.parametrize("language", ["vi", "en"])
def test_three_sources_survive_publication_and_serialization(language):
    def change(note, row, idea, main, first, second):
        triple(note, row, idea, main, first, second)
        if language == "en":
            note["observation"] = f'Card {main} ("Mai opens the box again") repeats cards {first} and {second}.'
            row["draft_reason"] = f"Card {main} repeats the action."

    note, findings, main, first = evaluate(change=change, language=language)
    assert note.observation == (
        'Thứ tự sai khi đoạn 3 (“Mai mở hộp lần nữa”) đứng sau các đoạn 1 và 2.'
        if language == "vi" else 'Passage 3 ("Mai opens the box again") repeats passages 1 and 2.'
    )
    assert "section-" not in str(findings) and all(t.quote in findings[0].message for t in note.targets)
    assert note.suggestion == ("Bỏ lần lặp." if language == "vi" else "Remove the repeat.")
    result = RevisionNoteResponse.model_validate(note)
    assert [(t.target_id, t.quote) for t in result.targets] == [
        (main["id"], main["text"]), (first["id"], first["text"]), ("section-0-part-1", "Mai lấy chìa khóa."),
    ]
    with pytest.raises(ValidationError):
        RevisionNoteResponse.model_validate({**result.model_dump(), "targets": result.targets * 2})


@pytest.mark.parametrize("damage", [
    "other_decision", "duplicate", "missing", "unlisted", "unquoted", "wrong_quote", "quoted_id",
    "wrong_reason", "quoted_reason", "extra", "advice", "different_main", "unsupported",
    "partial_reason", "ambiguous_excerpt", "explicit", "unsafe", "scene_count", "broken_id", "not_a_location",
])
def test_ambiguous_or_unsafe_three_card_review_stays_blocked(damage):
    def change(note, row, idea, a, b, c):
        triple(note, row, idea, a, b, c)
        obs = note["observation"]
        if damage == "other_decision":
            idea["supporting_card_ids"] = [c]
            row["supporting_card_ids"] = [b]
        elif damage == "duplicate":
            note["observation"] = obs.replace(f"và {c}", f"và {b}")
        elif damage == "missing":
            note["observation"] = obs.replace(f" và {c}", "")
        elif damage == "unlisted":
            note["observation"] = obs.replace(c, "section-99")
        elif damage == "unquoted":
            note["observation"] = obs.replace("“", "").replace("”", "")
        elif damage == "wrong_quote":
            note["observation"] = obs.replace("Mai mở hộp lần nữa", "Mai lấy chìa khóa.")
        elif damage == "ambiguous_excerpt":
            note["observation"] = obs.replace("Mai mở hộp lần nữa", "Mai mở hộp")
        elif damage == "quoted_id":
            note["observation"] = obs.replace(f"các thẻ {b} và {c}", f"‘các thẻ {b} và {c}’")
        elif damage == "wrong_reason":
            row["draft_reason"] = f"Thẻ {b} không phù hợp."
        elif damage == "partial_reason":
            row["draft_reason"] = f"Thẻ {a}-extra không phù hợp."
        elif damage == "quoted_reason":
            row["draft_reason"] = f"Nhân vật đọc ‘Thẻ {a}’."
        elif damage == "extra":
            note["observation"] += f" Xem {b}."
        elif damage == "advice":
            note["suggestion"] += f" Sửa {c}."
        elif damage == "different_main":
            row["draft_quote"] = {"card_id": b}
        elif damage == "unsupported":
            row["draft_comparison"] = "aligned"
        elif damage == "explicit":
            note["related_source"] = "first_support"
        elif damage == "unsafe":
            row["suggestion_comparison"] = "mismatch"
        elif damage == "scene_count":
            note["observation"] += " Mỗi thẻ là một cảnh."
        elif damage == "broken_id":
            note["observation"] = obs.replace(c, c + "-extra")
        else:
            note["observation"] = obs.replace("các thẻ", "tên nhân vật")

    with pytest.raises(ReviewEvidenceError):
        evaluate(change=change)


def test_resume_keeps_three_sources_from_one_unchanged_receipt(drafting, monkeypatch):  # noqa: F811
    mentor = drafting[1][0]
    original = mentor.request_structured
    lines = ["Mai mở hộp.", "Mai lấy chìa khóa.", "Mai mở hộp lần nữa."]
    expected = []

    def plan(request):
        result = original(request)
        if request.stage == "planning":
            result.output.story_plan.beginning.setup = " ".join(lines)
        return result

    def reply(body, case, english):
        data = by_role(body, case, english).json()
        part = data["candidates"][0]["content"]["parts"][0]
        raw = json.loads(part["text"])
        prompt = body["contents"][0]["parts"][0]["text"]
        cards = json.loads(prompt.split("Card review context (JSON data):\n")[1])["cards"]
        first, second, main = cards[:3]
        assert [c["text"] for c in cards[:3]] == lines
        expected.extend((c["id"], c["text"]) for c in (main, first, second))
        idea, row = raw["decision_checks"][:2]
        row["draft_quote"] = {"card_id": main["id"]}
        triple(raw["reviews"][0], row, idea, main["id"], first["id"], second["id"])
        part["text"] = json.dumps(raw)
        return httpx.Response(200, json=data)

    monkeypatch.setattr(mentor, "request_structured", plan)
    monkeypatch.setattr(recovery, "answer", reply)
    run = recovery.experiment(drafting, monkeypatch, backend="developer")
    info, saved = recovery.resume(run)
    assert len(run.sends) == 1 and not info.get("review_error")
    assert saved["project"]["draft"] == run.before["candidate"]["draft"]
    call, = [row for row in recovery.read(run)["calls"] if row["stage"] == "evaluation"]
    assert call == run.before["calls"][-1]
    assert "section-" in call["output"]["reviews"][0]["observation"]
    note, = saved["plan_review"]["revision_notes"]
    assert "section-" not in note["observation"]
    assert [(t["target_id"], t["quote"]) for t in note["targets"]] == expected


@pytest.mark.parametrize("scope", ["focused", "split"])
def test_three_sources_require_one_passage_in_a_whole_plan_review(monkeypatch, scope):
    import test_gemini_feedback_references as fixtures

    original = fixtures.review_context

    def limited_context(*args, **kwargs):
        ctx = original(*args, **kwargs)
        passage, = ctx["passages"]
        ids = passage["card_ids"]
        if scope == "focused":
            ctx["focus_card_ids"] = ids
        else:
            ctx["passages"] = [dict(passage, card_ids=ids[:1]), dict(passage, card_ids=ids[1:])]
        return ctx

    monkeypatch.setattr(fixtures, "review_context", limited_context)
    with pytest.raises(ReviewEvidenceError):
        evaluate(change=triple)

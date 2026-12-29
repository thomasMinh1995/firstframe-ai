"""The critic should not ask for an answer the author explicitly withheld."""

import pytest
import test_critic_optional_advice as sample
from test_critic_source_cards import select_cards

from app.application.revision_review import review_context

QUESTION = "Ai đã cất chìa khóa?"
RULE = "Giữ kín ai đã cất chìa khóa cho tới khi hết cảnh."


@pytest.mark.parametrize("tip,rule,pending,hidden", [
    (QUESTION, RULE, QUESTION, True),
    ("Ai cất chìa khóa?", RULE, QUESTION, True),
    (QUESTION, RULE, "Ai cất chìa khóa?", True),
    (QUESTION, "Không tiết lộ ai cất chìa khóa.", QUESTION, True),
    ("Ai đã cất chìa khóa dự phòng?", RULE, QUESTION, False),
    (QUESTION, "Giữ kín ai đã cất chìa khóa dự phòng.", QUESTION, False),
    (QUESTION, "Không cần giữ kín ai đã cất chìa khóa.", QUESTION, False),
    (QUESTION, RULE, "Ai về muộn?", False),
    ("Bạn muốn kết ở đâu?", RULE, QUESTION, False),
])
def test_gemini_open_question(monkeypatch, tip, rule, pending, hidden):
    monkeypatch.setattr(sample, "RULE", rule)
    monkeypatch.setattr(sample, "LINE", "Bình hỏi: “Ai cất chìa khóa?”")
    monkeypatch.setattr(sample, "NOTE", "Câu hỏi vẫn còn mở.")
    monkeypatch.setattr(sample, "review_context", lambda *a: review_context(*a, open_questions=[pending]))
    calls = []
    result = sample.critic(suggestion=tip, calls=calls, edit=select_cards)
    note, = result.revision_notes
    assert calls == ["evaluation"]
    assert result.passed is None and note.comparison == "uncertain"
    assert note.observation == sample.NOTE and note.targets[0].quote == sample.LINE
    assert note.suggestion == ("" if hidden else tip)
    assert any(f.criterion_id.startswith("suggestion-") for f in result.findings) == (not hidden)


@pytest.mark.parametrize("failure", ["wrong-card", "unsafe", "invented"])
def test_dropping_a_question_does_not_hide_invalid_evidence(monkeypatch, failure):
    from app.application.review_failure import ReviewEvidenceError

    monkeypatch.setattr(sample, "RULE", RULE)
    monkeypatch.setattr(sample, "NOTE", "Câu hỏi vẫn còn mở.")
    monkeypatch.setattr(sample, "review_context", lambda *a: review_context(*a, open_questions=[QUESTION]))

    def edit(review, checks):
        select_cards(review, checks)
        if failure == "wrong-card":
            checks[1]["draft_quote"] = {"card_id": "section-0"}
        elif failure == "unsafe":
            checks[1]["suggestion_comparison"] = "mismatch"
        else:
            review["observation"] = "Nhân vật nói “Chính tôi đã cất chìa khóa.”"

    with pytest.raises(ReviewEvidenceError):
        sample.critic(suggestion=QUESTION, edit=edit)

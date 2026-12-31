"""Synthetic single-source critiques using both public labels and provider IDs."""

import pytest
from test_gemini_feedback_references import evaluate

from app.application.review_failure import ReviewEvidenceError


def linked(language="vi", **changes):
    def change(note, check, idea, main, other, middle):
        assert main == "section-0-part-2"
        check.update(supporting_card_ids=[], draft_reason="Card 3 repeats the action.")
        if language == "vi":
            note.update(
                observation=f"Ở Card 3 ({main}), Mai mở hộp lần nữa trái với yêu cầu trong constraint-0.",
                suggestion="Sửa lại Card 3 để bỏ lần lặp.",
            )
        else:
            note.update(
                observation=f"In Card 3 ({main}), Mai opens the box again despite the rule in constraint-0.",
                suggestion="Edit Card 3 to remove the repetition.",
            )
        for key, value in changes.items():
            (note if key in note else check)[key] = value

    return evaluate(language=language, change=change)


@pytest.mark.parametrize("language", ["vi", "en"])
def test_render_confirmed_links_without_changing_evidence(language):
    note, findings, main, _ = linked(language)
    assert [(t.target_id, t.quote) for t in note.targets] == [(main["id"], main["text"])]
    assert "section-" not in str(findings) and "constraint-" not in str(findings)
    if language == "vi":
        assert (
            note.observation == "Ở đoạn này, Mai mở hộp lần nữa trái với yêu cầu trong Giới hạn 1."
        )
        assert note.suggestion == "Sửa lại đoạn này để bỏ lần lặp."
    else:
        assert (
            note.observation
            == "In this passage, Mai opens the box again despite the rule in Constraint 1."
        )
        assert note.suggestion == "Edit this passage to remove the repetition."


@pytest.mark.parametrize(
    "changes",
    [
        {"observation": "Ở Card 2 (section-0-part-2), khác với yêu cầu trong constraint-0."},
        {"observation": "Ở Card 3 (section-0-part-1), khác với yêu cầu trong constraint-0."},
        {"observation": "Ở Card 3 (section-0-part-2), khác với yêu cầu trong constraint-1."},
        {"observation": "Ở Card 3 (section-0-part-2), khác với yêu cầu trong constraint-0-extra."},
        {"observation": "Ở Card 3 (section-0-part-2), xem Card 1 trong constraint-0."},
        {"observation": "Ở Card 3 (section-0-part-2), nhân vật nói ‘trong constraint-0’."},
        {"observation": "Ở Card 3 (section-0-part-2), xem section-8 trong constraint-0."},
        {"suggestion": "Sửa lại Card 2."},
        {"suggestion": "Sửa lại ‘Card 3’."},
        {"suggestion": "Sửa lại section-0-part-2."},
        {"draft_reason": "Card 2 repeats the action."},
        {"draft_reason": "The text reads ‘Card 3’."},
        {"supporting_card_ids": ["section-0"]},
    ],
)
def test_conflicting_or_quoted_links_still_fail_closed(changes):
    with pytest.raises(ReviewEvidenceError) as error:
        linked(**changes)
    assert error.value.code == "invalid_card"

"""Synthetic feedback about an action, with a provider label and no quotation marks."""

import pytest
from test_gemini_feedback_references import evaluate

from app.application.review_failure import ReviewEvidenceError

MAIN = "section-0-part-2"
ACTION = "Mai mở hộp lần nữa"
OBS = f"Ở card {MAIN}, bản thảo viết {ACTION} thay vì cất chìa khóa."
WHY = f"Card {MAIN} ghi {ACTION} thay vì chỉ mở một lần."
ADVICE = "Sửa thành Mai cất chìa khóa."


def critique(text=OBS, reason=WHY, advice=ADVICE, *, support=True, mode="none", **checks):
    def change(note, row, idea, main, other, middle):
        assert main == MAIN
        note.update(observation=text, suggestion=advice)
        row.update(draft_reason=reason, supporting_card_ids=[other] if support else [], **checks)

    return evaluate(change=change, mode=mode)


@pytest.mark.parametrize("support", [True, False])
@pytest.mark.parametrize("prefix", ["Ở card", "Tại thẻ"])
def test_location_is_rendered_only_on_the_visible_review(support, prefix):
    note, findings, main, _ = critique(OBS.replace("Ở card", prefix), support=support)
    assert note.observation == OBS.replace(f"Ở card {MAIN}", prefix.split()[0] + " đoạn này")
    assert note.suggestion == ADVICE
    assert "section-" not in str(findings)
    assert [(t.target_id, t.quote) for t in note.targets] == [(main["id"], main["text"])]


@pytest.mark.parametrize("changes", [
    {"text": OBS.replace(MAIN, "section-0")},
    {"reason": WHY.replace(MAIN, "section-0")},
    {"text": OBS.replace(MAIN, MAIN + "-extra")},
    {"reason": WHY.replace(MAIN, MAIN + "-extra")},
    {"text": OBS.replace(ACTION, "Mai mở hộp")},
    {"reason": WHY.replace(ACTION, "Mai mở hộp")},
    {"text": OBS.replace(ACTION, "Mai mở hộp"), "reason": WHY.replace(ACTION, "Mai mở hộp")},
    {"text": OBS.replace(ACTION, ACTION + " vào buổi tối")},
    {"text": OBS.replace(ACTION, "Mai không mở hộp lần nữa")},
    {"reason": "Không phải " + WHY},
    {"text": f"‘{OBS}’"},
    {"reason": f"‘{WHY}’"},
    {"text": OBS + " Xem section-0."},
    {"reason": WHY + " Xem constraint-1."},
    {"text": OBS + " Xem Card 1."},
    {"advice": ADVICE + " Xem Card 2."},
    {"advice": ADVICE + f" Xem {MAIN}."},
    {"advice": "Sửa ‘section-0’."},
    {"text": OBS.split(" thay vì")[0]},
    {"mode": "first_support"},
    {"text": OBS + " Xem card 2."},
    {"reason": WHY + " Xem section-absent."},
    {"advice": ADVICE + " Xem card 2."},
])
def test_partial_conflicting_or_ambiguous_references_still_block_publication(changes):
    with pytest.raises(ReviewEvidenceError) as exc:
        critique(**changes)
    assert exc.value.code == "invalid_card"


def test_unsafe_advice_keeps_its_original_error():
    with pytest.raises(ReviewEvidenceError) as exc:
        critique(suggestion_comparison="mismatch")
    assert exc.value.code == "unsafe_suggestion"

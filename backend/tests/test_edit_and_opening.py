"""Synthetic feedback and action evidence, independent of evaluation briefs."""

import pytest
from test_gemini_feedback_references import evaluate
from test_staging_scene_evidence import scene, source

from app.application.opening_activity import Opening
from app.application.outline_cuts import outline_cut_problem
from app.application.review_failure import ReviewEvidenceError

MAIN = "section-0-part-2"
OBS = f"Bản thảo ở thẻ {MAIN} ghi 'Mai mở hộp lần nữa.' trái với yêu cầu."
EDIT = f"Sửa thẻ {MAIN} thành: Mai cất chìa khóa."
WHY = f"Thẻ {MAIN} ghi 'Mai mở hộp lần nữa.' làm lặp hành động."


def critique(text=OBS, edit=EDIT, reason=WHY, support=True):
    def change(note, row, idea, main, other, middle):
        assert main == MAIN
        note.update(observation=text, suggestion=edit)
        row.update(draft_reason=reason, supporting_card_ids=[middle] if support else [])

    return evaluate(change=change)


@pytest.mark.parametrize("support", [True, False])
def test_both_references_point_to_one_edit_even_with_context(support):
    note, findings, main, _ = critique(support=support)
    assert note.observation == OBS.replace(f"thẻ {MAIN}", "đoạn này")
    assert note.suggestion == "Sửa đoạn này thành: Mai cất chìa khóa."
    assert "section-" not in str(findings)
    assert [(t.target_id, t.quote) for t in note.targets] == [(MAIN, main["text"])]


@pytest.mark.parametrize("changes", [
    {"edit": EDIT.replace(MAIN, "section-0-part-1")},
    {"edit": EDIT.replace(MAIN, MAIN + "-extra")},
    {"edit": EDIT.replace(MAIN, f"'{MAIN}'")},
    {"edit": EDIT + " Xem constraint-0."},
    {"edit": EDIT + " Xem Card 1."},
    {"edit": EDIT.split(":")[0] + ":"},
    {"text": OBS.replace(MAIN, "section-0-part-1")},
    {"text": OBS.replace("mở hộp lần nữa", "lấy chìa khóa")},
    {"text": OBS + " Xem section-0."},
    {"reason": WHY.replace(MAIN, "section-0-part-1")},
    {"reason": WHY.replace("mở hộp lần nữa", "lấy chìa khóa")},
    {"reason": WHY + " Xem Card 2."},
])
def test_unresolved_edit_is_not_published(changes):
    with pytest.raises(ReviewEvidenceError) as exc:
        critique(**changes)
    assert exc.value.code == "invalid_card"


@pytest.mark.parametrize("line,ok", [
    ("Hà gõ các phím trên bàn phím máy tính đặt ở đầu bàn sát ban công.", True),
    ("Hà gõ các phím trên laptop tại bàn sát ban công.", True),
    ("Hà gõ phím tại bàn cạnh ban công.", True),
    ("Hà gõ các phím trên bàn phím đặt ở đầu bàn cạnh ban công.", True),
    ("Hà gõ các phím trên laptop ở đầu bàn cạnh cầu thang.", False),
    ("Hà gõ các phím trên laptop ở đầu bàn gần ban công.", False),
    ("Hà gõ các phím trên laptop ở đầu bàn cạnh ban công khác.", False),
    ("Hà gõ các phím trên laptop của Tú ở bàn cạnh ban công.", False),
    ("Hà ngồi ở đầu bàn sát ban công, tay gõ các phím trên bàn phím.", True),
    ("Hà chưa gõ các phím trên máy tính ở đầu bàn sát ban công.", False),
    ("Hà gõ các phím đàn ở đầu bàn sát ban công.", False),
    ("Hà gõ các phím trên bàn phím tại bàn sát tủ.", False),
    ("Hà gõ các phím trên laptop, Tú ở bàn sát ban công.", False),
    ("Tú gõ các phím trên máy tính ở đầu bàn sát ban công.", False),
    ("Hà nhìn ra sân. Hà gõ các phím trên laptop tại bàn sát ban công.", False),
])
def test_typing_at_a_specific_workstation(line, ok):
    assert Opening("Hà", "làm việc", "", "ở đầu bàn sát ban công").matches(line) is ok


@pytest.mark.parametrize("item,ok", [
    ("máy tính", True), ("đế màn hình máy tính", False), ("màn hình máy tính", False),
])
def test_lifting_a_component_does_not_relocate_the_machine(item, ok):
    ctx = source("Lan dọn bàn.", "Cảnh hai, Lan chuyển máy khỏi chỗ nắng rồi kéo ghế về phía sáng.")
    move = f"Lan nhấc {item} khỏi chỗ nắng."
    pull = "Lan kéo chân ghế gỗ về phía sáng."

    def check(action):
        return outline_cut_problem(ctx, [scene("Lan ngồi."), scene(action)], target=2)

    assert (check(move + " " + pull) is None) is ok
    assert check(pull + " " + move)
    assert check(move.replace("Lan", "Ông Hải") + " " + pull)


def test_verified_opening_still_requires_the_attempt_before_the_obstacle():
    ctx = source(
        "Lan làm việc ở đầu bàn sát ban công. Ông Hải thử dịch cuốn sổ. Tấm vách chắn ánh đèn.",
        "Cảnh một kết khi ông Hải dừng dịch cuốn sổ.",
        "Cảnh hai, Lan chuyển máy khỏi chỗ nắng rồi kéo ghế về phía sáng.",
    )
    lead = "Lan gõ các phím trên laptop đặt ở đầu bàn cạnh ban công."
    trial, block = "Ông Hải dịch cuốn sổ.", "Tấm vách chắn ánh đèn."
    last = scene("Lan nhấc máy tính khỏi chỗ nắng. Lan kéo chân ghế về phía sáng.")

    def check(start, first, second):
        row = scene(f"{start} {first} {second} Ông Hải dừng dịch cuốn sổ.")
        return outline_cut_problem(ctx, [row, last])

    assert check(lead, trial, block) is None
    assert "lần thử" in check(lead, block, trial)
    assert "mở đầu" in check(lead.replace("ban công", "cầu thang"), trial, block)

import pytest

from app.application.scene_action_check import ActionCheck


@pytest.mark.parametrize("motion, wording", [
    ("Hải vẫn đang lau kính", "Hải vẫn nhẹ nhàng lau kính, mắt nhìn ra sân."),
    ("Vy vẫn đang đánh máy", "Vy đang gõ phím máy tính, vai hơi rụt lại."),
    ("Hải vẫn đang xoay bút", "Hải tiếp tục xoay chiếc bút trong tay."),
])
def test_keep_equivalent_performance(motion, wording):
    assert ActionCheck((motion,), "").check(wording) == wording


@pytest.mark.parametrize("wording", [
    "Vy định lau kính.", "Vy đang lau bàn.", "Hải vẫn lau kính.",
    "Vy đang lau kính rồi dừng lại.", "Vy vẫn chưa lau kính.",
])
def test_do_not_relax_subject_object_or_timing(wording):
    assert ActionCheck(("Vy vẫn đang lau kính",), "").check(wording) == "Vy vẫn đang lau kính."


@pytest.mark.parametrize("steps, state, raw, expected", [
    (("Vy đặt bút xuống bàn",), "bút chạm bàn, cửa vẫn mở",
     "Vy nhẹ nhàng đặt chiếc bút xuống bàn, cửa vẫn mở.",
     "Vy nhẹ nhàng đặt chiếc bút xuống bàn, cửa vẫn mở."),
    (("Hải đặt sách lên ghế",), "sách nằm trên ghế, đèn vẫn sáng",
     "Hải đặt sách lên ghế. Sách nằm trên ghế, đèn vẫn sáng.",
     "Hải đặt sách lên ghế, đèn vẫn sáng."),
    (("Hải bóp phanh", "Xe dừng sát hiên"), "xe đứng yên sát hiên, máy vẫn nổ",
     "Hải bóp phanh.", "Hải bóp phanh. Xe dừng sát hiên, máy vẫn nổ."),
    (("Vy rút tay khỏi túi",), "tay vừa rời túi",
     "Vy rút tay khỏi túi. Tay vừa rời túi.", "Vy rút tay khỏi túi."),
    (("Vy đặt bút lên bàn",), "bút nằm trên bàn",
     "Vy đặt bút dưới bàn.", "Vy đặt bút lên bàn."),
    (("Vy nhấc gậy ra",), "gậy rời nước", "Vy ngập ngừng.", "Vy nhấc gậy ra khỏi nước."),
    (("Hải nhấc cốc", "đặt lên bàn"), "đáy cốc chạm bàn",
     "Hải cầm cốc.", "Hải nhấc cốc rồi đặt lên bàn. Đáy cốc chạm bàn."),
    (("Vy nâng cờ",), "cờ ngang vai, tay trái vẫn buông",
     "Vy nâng cờ ngang trán.", "Vy nâng cờ. Cờ ngang vai, tay trái vẫn buông."),
])
def test_compact_cut_preserves_every_distinct_fact(steps, state, raw, expected):
    check = ActionCheck(steps, state)
    assert check.check(raw) == expected
    assert check.check(expected) == expected


@pytest.mark.parametrize("action,stop,want", [
    ("An đặt chân trái lên phiến đá", "chân trái chạm đá, chân phải vẫn trên cát",
     "An đặt chân trái lên phiến đá, chân phải vẫn trên cát."),
    ("An đặt bát xuống tấm gỗ", "bát chạm gỗ, nắp vẫn mở",
     "An đặt bát xuống tấm gỗ, nắp vẫn mở."),
    ("An đặt bát xuống tấm kính", "đáy bát chạm kính", "An đặt bát xuống tấm kính. Đáy bát chạm kính."),
    ("An đặt chân trái lên phiến đá", "chân phải chạm đá", "An đặt chân trái lên phiến đá. Chân phải chạm đá."),
    ("An buộc ruy băng vào quai rồi thả tay", "tay An rời ruy băng, ruy băng vẫn buộc vào quai",
     "An buộc ruy băng vào quai rồi thả tay. Ruy băng vẫn buộc ở đó."),
    ("An buộc dây vào quai rồi thả tay", "tay An rời dây, dây vẫn buộc vào cọc",
     "An buộc dây vào quai rồi thả tay khỏi dây, dây vẫn buộc vào cọc."),
    ("An rút tay ra khỏi túi", "tay vừa rời túi, túi vẫn mở", "An rút tay ra khỏi túi, túi vẫn mở."),
])
def test_omit_only_identical_contact_or_attachment(action, stop, want):
    check = ActionCheck(tuple(action.split(" rồi ")), stop)
    assert check.check("An đi.") == want
    assert check.check(want) == want


def test_empty_action_slot_does_not_create_an_unusable_check():
    from app.application.scene_action_check import action_checks

    assert action_checks([{"block": 1, "actions": []}], "", "") == {}


def test_preview_does_not_overwrite_provider_event():
    from app.application.scene_action_check import checked_emitter

    event = {"index": 0, "block": {"kind": "action", "speaker": "", "text": "Vy lau bàn."}}
    seen = []
    emit = checked_emitter(seen.append, {0: ActionCheck(("Vy vẫn đang lau kính",), "")})
    emit(event)
    assert seen[0]["block"]["text"] == "Vy vẫn đang lau kính."
    assert event["block"]["text"] == "Vy lau bàn."

"""A delivery purpose may qualify a ride, but cannot establish a missing event."""
import unicodedata

import pytest
from test_stream_story_transition import (
    ADJUST, BALANCE, CHOICE, CUE, DELIVERY, ENTRY, IDEA, JOINED, PENDING, ROAD, RULE, TURN, ending_turn,
)


def delivery(**changes):
    return ending_turn(**{"start": DELIVERY, "base": BALANCE, **changes})


@pytest.mark.parametrize("start", [DELIVERY, DELIVERY.replace(" để mang quà đầu mùa cho mẹ", ""), ROAD])
@pytest.mark.parametrize("base", [BALANCE, ADJUST, CHOICE])
@pytest.mark.parametrize("repeat", [False, True])
def test_actual_ride_and_adjustment_preserve_both_scenes(start, base, repeat):
    assert delivery(start=start, base=base, turn=base if repeat else None) == (
        start, base + " " + TURN, ENTRY + " " + CUE)


def test_source_words_survive_different_people_objects_and_decomposed_unicode():
    def other(text):
        return text.replace("Huy", "An").replace("vải", "cam").replace("túi", "giỏ").replace("bếp", "sân")

    parts = delivery(start=other(DELIVERY), base=other(BALANCE), resolution=other(JOINED),
                     idea=unicodedata.normalize("NFD", other(IDEA)), rule=other(RULE))
    assert tuple(unicodedata.normalize("NFC", p) for p in parts) == tuple(
        other(s) for s in (DELIVERY, BALANCE + " " + TURN, ENTRY + " " + CUE))


@pytest.mark.parametrize("changes", [
    dict(start=ROAD.replace("hai túi vải", "hai túi sách")),
    dict(start=ROAD.replace("buộc Huy", "buộc Nam")),
    dict(start=ROAD.replace("sang trái", "sang phải")),
    dict(start=ROAD + " Huy xuống xe."),
    dict(start=DELIVERY.replace("Huy đạp", "Huy định đạp")),
    dict(start=DELIVERY.replace("Huy đạp", "Huy chưa đạp")),
    dict(start=DELIVERY.replace("Huy đạp", "Nam đạp")),
    dict(start=DELIVERY.replace("cho mẹ", "cho bạn")),
    dict(start=DELIVERY.replace("cho mẹ", "cho mẹ rồi đạp tiếp")),
    dict(start=DELIVERY.replace("hai túi vải", "hai túi sách")),
    dict(start=DELIVERY.replace("sang trái", "sang phải")),
    dict(start=DELIVERY.replace("buộc Huy", "buộc Nam")),
    dict(start=DELIVERY + " Huy xuống xe."),
    dict(start=DELIVERY + " Mẹ kéo ghế."),
    dict(idea=IDEA.replace("Mẹ muốn", "Bố muốn")),
    dict(idea=IDEA.replace("vải đầu mùa", "vải cuối mùa")),
    dict(idea=IDEA.replace(ENTRY, "")), dict(idea=IDEA.replace(TURN, "")),
    dict(idea=IDEA.replace(TURN, TURN + " " + TURN)),
    dict(idea=IDEA.replace(CHOICE, "")),
    dict(base=BALANCE.replace("xuống xe", "định xuống xe")),
    dict(base=BALANCE.replace("hai quai", "một quai")),
    dict(base=BALANCE.replace("cân bằng", "cân bằng rồi dắt xe")),
    dict(base=BALANCE.replace("cân bằng", "đặt vải lên bàn")),
    dict(resolution=JOINED.replace("lăn thẳng", "lệch trái")),
    dict(resolution=JOINED.replace("đặt vải", "đặt sách")),
    dict(resolution=JOINED.replace("và xoa", "và mẹ xoa")),
    dict(image=CUE + " Huy đáp."), dict(extra=["Không cho Huy dắt xe."]),
    dict(extra=["Cảnh một cắt ngay sau khi Huy xuống xe."]),
    dict(fixed={"Ending": JOINED + " " + CUE}),
])
def test_unverified_purpose_or_conflict_keeps_the_author_decision(changes):
    beginning, middle, ending = delivery(**changes)
    assert beginning == changes.get("start", DELIVERY)
    assert PENDING in middle and TURN not in middle
    assert not ending.startswith(ENTRY)

"""A closing line is not a turn. Restore only a complete, sourced transition."""
import unicodedata

import pytest
from test_stream_story_transition import (
    CHOICE, CUE, ENTRY, IDEA, RULE, START, TURN, PENDING, assemble,
    RESERVED_OPENING as OPENING, RESERVED_PLACED as PLACED, RESERVED_QUOTE as QUOTE,
)


def staged(turn=CUE, **changes):
    return assemble(turn, **({"start": OPENING, "base": CHOICE, "resolution": PLACED,
                              "image": CUE, "full": True} | changes))


@pytest.mark.parametrize("turn", [
    QUOTE, CUE, TURN + " " + QUOTE, TURN + " " + CUE, QUOTE[1:-1],
    TURN + " " + QUOTE[1:-1], '"' + QUOTE[1:-1] + '"',
])
@pytest.mark.parametrize("opening", [OPENING, START])
@pytest.mark.parametrize("placement", [PLACED, ENTRY])
def test_verified_transition_and_entry_come_from_author_once(turn, opening, placement):
    sections = staged(turn, start=opening, resolution=placement)
    assert sections == (opening, CHOICE + " " + TURN, ENTRY + " " + CUE)
    for beat in ("dắt xe", "lăn thẳng", "nằm yên", "Vào bếp", "đặt hai túi", "xoa", "kéo ghế", "Ngồi xuống"):
        assert " ".join(sections).count(beat) == 1


def test_contents_come_from_the_authors_wish():
    opening = OPENING.replace("vải đầu mùa", "vải chín")
    assert staged(start=opening, idea=IDEA.replace("vải đầu mùa", "vải chín")) == (
        opening, CHOICE + " " + TURN, ENTRY + " " + CUE)


def test_preserve_verbatim_evidence_across_names_props_and_unicode():
    def change(s):
        return s.replace("Huy", "An").replace("mẹ", "bà").replace("Mẹ", "Bà").replace(
            "túi", "giỏ").replace("vải", "cam").replace("bếp", "sân")

    def nfd(s):
        return unicodedata.normalize("NFD", change(s))

    sections = staged(change(CUE), start=change(OPENING), idea=nfd(IDEA), rule=change(RULE),
                      base=change(CHOICE), resolution=change(PLACED), image=change(CUE))
    assert sections == (change(OPENING), change(CHOICE) + " " + nfd(TURN), nfd(ENTRY + " " + CUE))


@pytest.mark.parametrize("changes", [
    dict(turn=CUE.replace("Mẹ", "Huy")), dict(turn=CUE.replace("ăn", "đi")),
    dict(turn=CUE + " Huy đáp."), dict(turn=CUE + " " + TURN),
    dict(turn=TURN.replace("Huy", "Nam") + " " + CUE),
    dict(turn=TURN.replace("lăn thẳng", "lệch trái") + " " + CUE),
    dict(turn="Huy định dắt xe. " + CUE), dict(turn=QUOTE + " " + QUOTE),
    dict(start=OPENING.replace("Huy đạp", "Huy định đạp")),
    dict(start=OPENING.replace("trái", "phải")), dict(start=OPENING.replace("khiến Huy", "khiến Nam")),
    dict(start=OPENING.replace("túi vải", "túi sách")), dict(start=OPENING + " Huy xuống xe."),
    dict(base=CHOICE.replace("kéo hai", "kéo một")), dict(base=CHOICE.replace("Huy", "Nam")),
    dict(idea=IDEA.replace(TURN, "")), dict(idea=IDEA.replace(TURN, TURN + " " + TURN)),
    dict(idea=IDEA.replace(CHOICE + " " + TURN, TURN + " " + CHOICE)),
    dict(idea=IDEA.replace("lăn thẳng", "lệch trái")), dict(idea=IDEA.replace("Huy dắt", "Huy định dắt")),
    dict(idea=IDEA.replace(ENTRY, "")), dict(idea=IDEA.replace("Vào bếp", "Vào sân")),
    dict(idea=IDEA.replace("rồi xoa", "rồi Nam xoa")),
    dict(idea=IDEA.replace("Mẹ muốn", "Bố muốn")),
    dict(idea=IDEA.replace("hai túi nằm yên", "hai hộp nằm yên")),
    dict(start=OPENING.replace("vải đầu mùa", "cam đầu mùa")),
    dict(resolution=PLACED.replace("vải", "sách")), dict(resolution=PLACED.replace("rồi xoa", "rồi mẹ xoa")),
    dict(resolution=PLACED.replace("lên bàn", "xuống ghế")), dict(resolution=PLACED.replace("Huy", "Nam")),
    dict(resolution=CUE, image=None), dict(image=CUE + " Huy đáp."),
    dict(image=CUE.replace("Mẹ", "Nam")), dict(image=CUE.replace("kéo ghế", "kéo ghế rồi kéo ghế")),
    dict(rule=RULE.replace("Huy và mẹ", "Huy và bố")), dict(rule=RULE.replace("trước khi", "sau khi")),
    dict(extra=["Không cho Huy dắt xe."]), dict(extra=["Cảnh một cắt ngay sau khi Huy xuống xe."]),
    dict(fixed={"Ending": PLACED + " " + CUE}),
])
def test_conflict_ambiguity_or_unverified_words_keep_review(changes):
    _, middle, _ = staged(**changes)
    assert PENDING in middle and TURN not in middle

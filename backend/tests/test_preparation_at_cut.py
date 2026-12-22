"""The same container has one location at the cut and changes state after serving."""
from types import SimpleNamespace

import pytest

from app.api.schemas.projects import AuthorContext
from app.application.outline_cuts import outline_cut_problem
from app.application.scene_development import _safe_reaction
from app.application.scene_rehearsal import rehearsal

SET = "Linh cầm lấy chiếc cốc trống bằng hai tay và đặt nó xuống sát cạnh khay."
MOVE = "Linh đẩy cốc sữa về phía bà."
END = "Linh buông tay khỏi cốc sữa đã đặt trước bà."
STATE = "Hai cốc còn trên khay và chưa ai uống."


def check(setup, state=STATE, *, target=None, obj="cốc", surface="khay"):
    def rename(line):
        return line.replace("cốc", obj).replace("khay", surface)

    source = AuthorContext(idea="Linh và bà chia phần nước.", clarifications=[], pending_questions=[],
                           constraints=["Đúng hai cảnh.", rename(f"Dừng khi {END} {state}")])
    scenes = [SimpleNamespace(id="1", characters="Linh", action=rename("Linh bưng khay vào.")),
              SimpleNamespace(id="2", characters="Linh, Bà Hoa", action=rename(f"{setup} {MOVE} {END}"))]
    return outline_cut_problem(source, scenes, target=target)


@pytest.mark.parametrize("obj,surface", [("bát", "mâm"), ("cốc", "khay")])
@pytest.mark.parametrize("line", [SET, "Linh đặt cốc trống cạnh khay.", "Linh đặt chiếc cốc xuống bên cạnh khay."])
def test_keep_the_promised_pair_on_its_surface(obj, surface, line):
    issue = check(line, obj=obj, surface=surface)
    assert issue and "Cảnh 2" in issue and surface in issue
    assert check(line, target=1, obj=obj, surface=surface) is None
    assert check(line, target=2, obj=obj, surface=surface) == issue


@pytest.mark.parametrize("line", [
    SET.replace("sát cạnh", "trên"), "Linh đặt thìa xuống cạnh khay.",
    "Linh chưa đặt cốc trống cạnh khay.", "Linh nói “Đặt cốc trống cạnh khay.”",
    SET + " Linh đặt lại chiếc cốc lên khay.", SET + " Linh đưa cốc sữa trở lại trên khay.",
    "Linh đặt cốc thứ ba cạnh khay.", "Linh đặt cốc trống cạnh khay khác.",
])
def test_keep_valid_locations_and_distinct_objects(line):
    assert check(line) is None
    assert check(SET, state="") is None


INITIAL = "Bà Hoa đặt chiếc bát trống trên mâm."
FILL = "Linh múc nước canh từ bát lớn sang bát trống."
LOOK = "Linh quan sát bát trống."


@pytest.mark.parametrize("fill", [FILL, "Bà Hoa rót sữa vào chiếc bát trống."])
@pytest.mark.parametrize("look", [LOOK, "Bà Hoa hạ tầm mắt xuống bát trống."])
def test_do_not_suggest_or_accept_an_empty_container_after_filling(fill, look):
    cast = ["Linh", "Bà Hoa"]
    known = f"{INITIAL} {fill}"
    assert not _safe_reaction(look, cast, known, {})
    beat = dict(before_cast=cast, action="Linh mời bà.", lead_in="before_2", reaction_slots=4)
    cues = rehearsal({"entry_state": known, "approved_beats": [beat]}, set())
    assert cues["before_2"] and "bát trống" not in " ".join(cues["before_2"])


@pytest.mark.parametrize("before", [
    "", "Linh chưa rót sữa vào bát trống.", "Linh nhớ lời bà dặn múc canh vào bát trống.",
    FILL + " Bà Hoa lấy thêm một bát trống.", "Linh rót sữa vào cốc trống.",
])
def test_keep_valid_reactions(before):
    assert _safe_reaction(LOOK, ["Linh", "Bà Hoa"], INITIAL + " " + before, {})

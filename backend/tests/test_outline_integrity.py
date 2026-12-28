import pytest
from test_linked_motion import CARRY, HOLD, attempt
from test_motion_at_cut import CARRY as DELIVERY
from test_motion_at_cut import RULE, single
from test_object_reference import END, START
from test_scene_review_anchors import project_client, proposal  # noqa: F401
from test_staging_scene_evidence import scene, source
from test_targeted_outline_repair import GOOD, Model, send

from app.application.outline_cuts import outline_cut_problem
from app.application.scene_count import SceneCountConflict
from app.application.scene_evidence import repeated_lift


@pytest.mark.parametrize("line,ok", [
    ("Rèm chắn ánh đèn, An không thấy đường.", True),
    ("Rèm chắn ánh đèn khiến An chưa thấy đường.", True),
    ("Rèm chắn ánh đèn, An cúi xuống để nhìn.", True),
    ("Rèm không chắn ánh đèn, An cúi xuống.", False),
    ("Nếu An đứng dậy, rèm chắn ánh đèn.", False),
    ("Rèm chắn cửa, An cúi xuống để tìm ánh đèn.", False),
    ("Rèm chắn cửa, ánh đèn vẫn sáng.", False),
    ("Rèm chắn ánh đèn nếu An đứng lên.", False),
    ("Rèm chắn ánh đèn?", False),
])
def test_only_observed_effect_counts(line, ok):
    assert (not attempt(HOLD, CARRY, line)) == ok


@pytest.mark.parametrize("lift,put,ok", [
    ("bộ đèn ngủ khỏi giá", "bộ đèn ngủ xuống bàn", True),
    ("bộ đèn ngủ từ giá", "bộ đèn ngủ xuống bàn", True),
    ("bộ đèn ngủ khỏi giá", "bộ đèn ngủ lên giá", False),
    ("bộ đèn ngủ khỏi giá", "bộ đèn bàn xuống bàn", False),
    ("dây đèn khỏi giá", "dây đèn xuống bàn", False),
    ("bộ đèn ngủ khỏi bàn", "bộ đèn ngủ xuống sàn", False),
])
def test_repeat_full_name_after_explicit_origin(lift, put, ok):
    ctx = source("Bộ đèn ngủ ở trên giá.", "Cảnh hai, An dời đèn khỏi giá rồi kéo ghế về phía phải.")
    line = f"An nhấc {lift} rồi đặt {put}."
    rows = [scene(START, "An"), scene(line + END, "An")]
    assert (not outline_cut_problem(ctx, rows)) == ok


@pytest.mark.parametrize("how", ["thật cẩn thận", "một cách cẩn thận"])
def test_careful_placement(how):
    assert not outline_cut_problem(RULE, [single(f"{DELIVERY} An đặt bình nước trước mẹ {how}.")])


@pytest.mark.parametrize("word", ["b�nh", "b\u200bình", "vẽi"])
def test_repair_damaged_text_before_writer(proposal, word):  # noqa: F811
    wrong = f"An nhìn {word}. {GOOD}"
    model = Model([wrong], [GOOD])
    assert send(proposal, model).scenes[0].action == GOOD
    target, = model.sent[1]["repair_targets"]
    error, = target["violations"]
    assert error["code"] == "text_damage" and error["field"] == "action"
    assert word in error["evidence"] and target["scene"] == 1
    assert model.sent[0]["author_intent"] == model.sent[1]["author_intent"]


def test_repeated_corruption_stops_after_one_repair(proposal):  # noqa: F811
    model = Model(["An nhìn b�nh. " + GOOD])
    with pytest.raises(SceneCountConflict, match="Cảnh 1"):
        send(proposal, model)
    assert len(model.sent) == 2


@pytest.mark.parametrize("word", ["bình", "bi\u0300nh", "Heidi", "🪁"])
def test_unicode_and_font_coverage_are_separate(word):
    assert not outline_cut_problem(RULE, [scene(f"An nhìn {word}. {GOOD}", "An, Bà Nhàn")])


@pytest.mark.parametrize("next_step,ok", [
    ("An nhấc hộp gỗ sang một bên.", False),
    ("An nhấc hộp gỗ sang một bên kệ.", False),
    ("An hạ hộp gỗ xuống bàn. An nhấc hộp gỗ sang một bên.", True),
    ("An dịch hộp gỗ sang một bên.", True),
    ("An nhấc hộp gỗ lên cao hơn.", True),
    ("An nhấc đèn sang một bên.", True),
])
def test_lateral_lift_requires_a_reset(next_step, ok):
    stop = "An đặt hộp cạnh quạt."
    row = scene(f"An nhấc hộp gỗ lên khỏi bàn. {next_step} {stop}", "An")
    assert (not repeated_lift(row, stop)) == ok


def test_flag_the_affected_scene_and_field_only():
    ctx = source("Căn bếp.", "Đúng hai cảnh.")
    rows = [scene("An đứng lên.", "An"), scene("An ra ngoài.", "An")]
    rows[1].id = "two"
    links = {"two": "An đi qua c�ng."}
    assert not outline_cut_problem(ctx, rows, target=1, transitions=links)
    assert "Cảnh 2" in outline_cut_problem(ctx, rows, transitions=links)
    assert "transition" in outline_cut_problem(ctx, rows, target=2, transitions=links)

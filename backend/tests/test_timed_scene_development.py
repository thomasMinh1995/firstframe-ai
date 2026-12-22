"""Bounded performance is directed at the body of the scene, counted only after validation."""
from uuid import uuid4

import pytest

from app.application.screenplay_writing import write_scene
from test_performable_scene_time import ScenePerformance
from test_scene_development import END, OPEN, Writer, basket
from test_scene_dialogue_timing import ANSWER, ASK, scene, spoken


def run(p, leads=None, dialogue=()):
    provider = ScenePerformance(leads, dialogue)
    before = p.model_dump()
    result = write_scene(p, provider)
    assert p.model_dump() == before
    request, = provider.calls
    assert result.parameters["request_bytes"] <= 12000
    return result, request, provider.data


@pytest.mark.parametrize("line", [
    "Lan quan sát nan tre.", "Lan dõi mắt theo bàn tay bà Tâm.",
    "Bà Tâm quan sát đầu nan tre.", "Bà Tâm hướng mắt về phía Lan.",
    "Lan thu khuỷu tay sát sườn.", "Bà Tâm nghiêng người về phía Lan.",
    "Bà Tâm điều chỉnh góc cổ tay.", "Lan chụm đầu ngón tay.",
    "Lan khom lưng.", "Bà Tâm nhích trọng tâm về phía trước.",
    "Lan ngả người về phía sau.", "Lan hạ tầm mắt xuống đầu nan tre.",
])
def test_keep_a_new_visible_response_to_the_person_or_material_in_front_of_them(line):
    result, _, _ = run(basket(), {3: line})
    assert result.scene.blocks[2].text == line + " " + END[2]
    assert result.parameters["performance"] == {"retained": 1, "estimated_seconds": 20}


@pytest.mark.parametrize("line", [
    "Lan dõi mắt theo mép nan ra khỏi khe.", "Lan co ngón tay giữ sợi dây căng.",
    "Lan xoa tay vào khe hẹp.", "Lan nghiêng đầu qua khe hẹp.",
    "Lan co ngón tay vào chiếc nan tre lần hai.", "Lan duỗi thẳng các nếp vải.",
    "Lan điều chỉnh góc cổ tay.",  # Only her partner is gripping the material.
    "Lan quan sát đầu sợi chỉ.", "Lan quan sát nan tre rồi kéo ra.",
    "Lan quan sát khe.", "Bà Tâm quan sát nhát cắt cuối cùng.",
    "Bà Tâm hướng mắt về phía bà Hoa.", "Bà Tâm điều chỉnh góc cổ tay Lan.",
    "Lan hạ tầm mắt xuống nan tre đã luồn xong.", "Lan chụm đầu ngón tay của mẹ.",
    "Lan thu khuỷu tay sát sườn rồi bước ra.", "Bà Tâm khom lưng buông tay.",
    "Lan chụm đầu ngón tay và nhấc rổ.", "Lan nhắm mắt 15 giây.",
    "Lan hạ tầm mắt xuống bàn tay mình rồi ngừng đan.", "Bà Tâm ngả người về phía khách.",
])
def test_no_future_or_unknown_work_release_new_prop_or_invented_pause(line):
    result, _, _ = run(basket(), {3: line})
    assert [b.text for b in result.scene.blocks] == END
    assert result.parameters["performance"]["retained"] == 0


def test_only_the_visible_partner_can_be_the_target_before_the_cut():
    result, _, _ = run(basket(), {1: "Lan dõi mắt theo bàn tay bà Tâm.",
                                  2: "Lan dõi mắt theo bàn tay bà Tâm."})
    assert result.scene.blocks[0].text == END[0]
    assert result.scene.blocks[1].text == "Lan dõi mắt theo bàn tay bà Tâm. " + END[1]


@pytest.mark.parametrize("lead", ["", "Bà Tâm buông tay. Lan hỏi vì sao.", "Lan chờ 45 giây."])
def test_sparse_reply_exposes_shortfall_without_padding_or_an_extra_call(lead):
    result, request, data = run(basket(), {2: lead})
    assert [b.text for b in result.scene.blocks] == END
    assert "dialogue" not in request.response_model.model_fields
    assert "60–90" in request.instructions and "phần thân" in request.instructions
    assert result.parameters["scene_timing"] == {
        "min_seconds": 60, "max_seconds": 90, "short_by": 44, "over_by": 0,
    }
    assert data["approved_beats"][-1]["reaction_slots"] <= 1


@pytest.mark.parametrize("tight", [False, True])
def test_count_only_the_real_exchange_even_at_the_context_limit(tight):
    p = scene()
    p.source_screenplay.source_outline.source.context.constraints[0] = "Phim 2 phút, đúng hai cảnh."
    beats = [(1, *ASK), (1, *ANSWER)]
    if tight:
        before, _, _ = run(p)
        p.instructions = "a" * (11980 - before.parameters["request_bytes"])
    result, _, data = run(p, {3: "Lan quan sát đầu nan tre."}, beats)
    assert data["author_request"] == p.instructions
    assert spoken(result.scene.blocks) == [ASK, ANSWER]
    expected = round(20 + sum(len(text.split()) for _, _, text in beats) * 60 / 190)
    assert result.parameters["performance"]["estimated_seconds"] == expected
    assert result.parameters["scene_timing"]["short_by"] == 60 - expected
    assert result.scene.blocks[-1].text.endswith(END[-1])


def test_dense_approved_scene_keeps_every_action_and_reports_the_overrun():
    p = basket(0)
    outline = p.source_screenplay.source_outline
    outline.scene_budgets = {outline.scenes[0].id: 11, outline.scenes[1].id: 139}
    result = write_scene(p, Writer([""] * len(OPEN)))
    assert [b.text for b in result.scene.blocks] == OPEN
    assert result.parameters["scene_timing"]["over_by"] == 0
    outline.source.context.constraints[0] = "Phim 150 giây, đúng hai cảnh."
    result = write_scene(p, Writer([""] * len(OPEN)))
    assert result.parameters["scene_timing"]["over_by"] == 1


@pytest.mark.parametrize("locked,weights,expected", [
    (True, (40, 110), [(40, 40), (80, 140)]), (False, (63, 87), [(50, 76), (70, 104)]),
])
def test_weighted_allocations_preserve_scene_locks_and_sum_to_both_film_limits(locked, weights, expected):
    for i in range(2):
        p = basket(i)
        outline = p.source_screenplay.source_outline
        if locked:
            outline.source.context.constraints.append("Cảnh một dài 40 giây.")
        outline.scene_budgets = {s.id: v for s, v in zip(outline.scenes, weights, strict=True)}
        result, _, _ = run(p)
        timing = result.parameters["scene_timing"]
        assert (timing["min_seconds"], timing["max_seconds"]) == expected[i]
        assert result.parameters["target_scene_seconds"] == weights[i]


def test_no_prescribed_body_routine_and_no_motion_that_requires_standing_while_seated():
    p = basket()
    p.source_screenplay.scenes[0].blocks[0].text = "Lan đang ngồi bên khung đan."
    result, request, _ = run(p, {1: "Lan đổi trọng tâm sang chân trái. Lan quan sát khung đan."})
    assert "chân trái" not in request.instructions
    assert result.scene.blocks[0].text == "Lan quan sát khung đan. " + END[0]


@pytest.mark.parametrize("description", [
    "Lan chưa thấy rổ tre.", "Lan định tìm rổ tre.", "Bà Tâm hỏi có rổ tre không?",
    "Lan tưởng tượng ra rổ tre.", "Lan không mang theo rổ tre.",
])
def test_reference_to_an_absent_prop_does_not_make_it_visible(description):
    p = basket()
    p.source_screenplay.scenes[0].blocks[0].text = description
    result, _, _ = run(p, {2: "Lan quan sát rổ tre."})
    assert [b.text for b in result.scene.blocks] == END


def test_two_playable_scenes_can_reach_the_range_after_filtering_with_both_stops_intact():
    first = [OPEN[0], "Lan lựa một thanh nan tre.", "Lan so đầu nan với khe đan.", *OPEN[1:]]
    second = [END[0], "Bà Tâm đỡ khung đan.", *END[1:]]
    original = [
        {1: "Lan khom lưng.",
         2: "Lan quan sát khung đan. Lan nghiêng đầu. Lan duỗi các ngón tay.",
         3: "Lan dõi mắt theo thanh nan tre. Lan thu khuỷu tay sát sườn. Lan xoay nhẹ cổ tay.",
         4: "Lan hạ tầm mắt xuống khe đan. Lan chụm đầu ngón tay. Lan khẽ mím môi.",
         5: "Lan ngả người về phía sau."},
        {1: "Lan nhìn đầu nan tre. Lan hạ thấp vai.",
         2: "Bà Tâm dõi mắt theo bàn tay Lan. Lan nghiêng người về phía bà Tâm.",
         3: "Lan nhìn bàn tay bà Tâm. Bà Tâm quan sát khung đan. Bà Tâm khom lưng.",
         4: "Lan hạ tầm mắt xuống đầu nan tre. Bà Tâm điều chỉnh góc cổ tay. Lan khép các ngón tay.",
         5: "Bà Tâm hướng mắt về phía Lan."},
    ]
    total = 0
    for i, actions in enumerate((first, second)):
        p = basket(i)
        p.source_screenplay.source_outline.scenes[i].action = " ".join(actions)
        result, _, _ = run(p, original[i])
        assert [b.text for b in result.scene.blocks] == [
            original[i][j] + " " + action for j, action in enumerate(actions, 1)]
        total += result.parameters["performance"]["estimated_seconds"]
        assert result.parameters["scene_timing"]["short_by"] == 0
        assert result.parameters["scene_timing"]["over_by"] == 0
    assert total == 128


def test_rehearsal_suggestions_are_optional_and_only_use_people_and_objects_already_present():
    result, _, data = run(basket())
    assert [b.text for b in result.scene.blocks] == END
    suggestions = data["rehearsal"]
    assert "Bà Tâm" not in str(suggestions.get("before_1"))
    for beat in data["approved_beats"]:
        if name := beat.get("lead_in"):
            assert len(suggestions.get(name, [])) <= beat["reaction_slots"] + 1
    assert "buông tay" not in str(suggestions)
    assert "nan tre" in str(suggestions)
    assert any("Bà Tâm" in line for line in suggestions["before_3"])
    assert "Bà Tâm đổi góc cổ tay." in suggestions["before_3"]
    assert "đổi góc cổ tay" not in str(suggestions["before_2"])


def test_no_rehearsal_options_for_immediate_results_or_prohibited_additions():
    p = basket(0)
    p.source_screenplay.source_outline.scenes[0].action = "Lan nhìn nan tre. Lan thử luồn nan. Nan bị kẹt. Lan dừng tay."
    _, _, data = run(p)
    assert "before_3" not in data.get("rehearsal", {})
    p = basket()
    p.instructions = "Không thêm cử chỉ."
    result, _, data = run(p, {3: "Lan khom lưng."})
    assert [b.text for b in result.scene.blocks] == END
    assert "rehearsal" not in data and result.parameters["performance"]["retained"] == 0


def test_compound_author_actions_do_not_create_noun_fragments_or_an_early_partner():
    p = basket()
    outline = p.source_screenplay.source_outline
    p.source_screenplay.scenes[0].blocks[0].text = "Lan giữ nắp để mở hộp. Mép vải cuốn vào khe."
    outline.scenes[1].action = "Bà Tâm sang đỡ. Lan giữ chậu một mình. " + " ".join(END[1:])
    _, _, data = run(p)
    rows = data.get("rehearsal", {})
    assert "Bà Tâm" not in str(rows.get("before_1"))
    for fragment in ("nắp để", "cuốn vào", "chậu một", "đầu sợi.", "bát có"):
        assert fragment not in str(rows)


@pytest.mark.parametrize("earlier", [False, True])
def test_cut_does_not_restart_the_previous_sequence_of_gestures(earlier):
    p = basket()
    blocks = p.source_screenplay.scenes[0].blocks
    blocks.insert(0, blocks[0].model_copy(update={"id": str(uuid4()),
                                                 "text": "Lan xoay nhẹ cổ tay. Lan chụm đầu ngón tay."}))
    if earlier:
        for text in ("Lan cúi xuống.", "Lan khom lưng.", "Lan lựa nan."):
            blocks.insert(1, blocks[0].model_copy(update={"id": str(uuid4()), "text": text}))
    result, _, data = run(p, {1: "Lan xoay cổ tay. Lan chụm đầu ngón tay. Lan duỗi các ngón tay."})
    assert result.scene.blocks[0].text == "Lan duỗi các ngón tay. " + END[0]
    assert not any("chụm" in row or "xoay" in row for row in data["rehearsal"].get("before_1", []))


def test_rehearse_a_joint_load_between_lifting_and_setting_down_without_an_early_release():
    p = basket()
    p.source_screenplay.source_outline.scenes[1].action = (
        "Bà Tâm đến cạnh Lan. Hai mẹ con cùng nhấc khung đan. Hai mẹ con đưa khung qua cửa. "
        "Họ đặt khung xuống bàn. Bà Tâm buông tay.")
    _, _, data = run(p)
    after_lift, before_landing = (data["rehearsal"][f"before_{n}"] for n in (3, 4))
    assert after_lift and before_landing and set(after_lift).isdisjoint(before_landing)
    moves = after_lift + before_landing
    assert any("trọng tâm" in line or "hạ thấp vai" in line for line in moves)
    assert not any("buông" in line or "đặt" in line for line in moves)


def test_arrival_and_a_compound_noun_do_not_authorize_a_new_person_or_item():
    p = basket()
    p.source_screenplay.scenes[0].blocks[0].text = "Lan đứng bên cửa sổ."
    p.source_screenplay.source_outline.scenes[1].action = "Bà Tâm bưng khung đan tới. " + " ".join(END[1:])
    result, _, data = run(p, {1: "Lan quan sát sổ. Bà Tâm khom lưng. Lan quan sát cửa sổ."})
    assert result.scene.blocks[0].text == "Lan quan sát cửa sổ. Bà Tâm bưng khung đan tới."
    assert "quan sát sổ." not in str(data.get("rehearsal"))
    assert data["approved_beats"][0]["before_cast"] == ["Lan"]

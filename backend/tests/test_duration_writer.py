import pytest
from test_scene_development import END, OPEN, Writer, basket, develop

from app.application.screenplay_composition import SceneSourceConflict
from app.application.screenplay_writing import write_scene


@pytest.mark.parametrize("duration", ["120 giây", "121 giây", "150 giây", "301 giây", "7 phút"])
@pytest.mark.parametrize("index", [0, 1])
def test_no_conflicting_seconds_for_setup_turn_or_cut(index, duration):
    actions = END if index else OPEN
    blocks, data = develop(basket(index, duration), [""] * len(actions))
    pace = data["scene_pacing"]
    beats = data["approved_beats"]
    assert blocks == actions
    assert [b["action"] for b in beats] == actions
    seconds = [b["seconds"] for b in beats]
    assert seconds[-1] == pace["cut_seconds"]
    assert seconds[0] == pace["setup_seconds"]
    assert sum(seconds[1:-1]) == pace["development_seconds"]
    assert sum(seconds) == data["target_scene_seconds"]


@pytest.mark.parametrize("gesture", ["nhướng mày", "nhắm mắt", "nhăn trán", "đảo mắt", "trừng mắt"])
def test_keep_one_safe_visible_response_without_overwriting_action_or_silence(gesture):
    blocks, data = develop(basket(), [f"Lan {gesture}.", f"Lan khẽ {gesture}.", f"Bà Tâm {gesture}.", ""])
    assert blocks == [f"Lan {gesture}. " + END[0], END[1], f"Bà Tâm {gesture}. " + END[2], END[-1]]


@pytest.mark.parametrize(
    "gesture",
    [
        "Lan nhướng mày rồi buông tay.",
        "Lan nhắm mắt và nói.",
        "Lan nhăn trán nhìn chiếc đồng hồ.",
        "Lan trừng mắt gọi Mai.",
        "Lan đảo mắt rồi bước ra sân.",
        "Bà Tâm nhướng mày.",
    ],
)
def test_never_accept_extra_event_future_cast_or_prop(gesture):
    blocks, data = develop(basket(), [gesture, "", "", ""])
    assert blocks == END


def test_a_single_cut_is_not_a_three_minute_opening():
    p = basket(0, "7 phút")
    p.source_screenplay.source_outline.scenes[0].action = OPEN[-1]
    provider = Writer(["Lan nhướng mày."])
    with pytest.raises(SceneSourceConflict, match=r"(?i)(trước|bổ sung|mở rộng|làm rõ)"):
        write_scene(p, provider)
    assert not provider.calls


def test_two_actions_keep_the_cut_short_and_a_short_solo_hold_is_valid():
    from app.application.scene_development import scene_pacing, timed_beats

    beats = timed_beats(OPEN[-2:], ["Lan"], 75, True, False, "")
    assert [beat["seconds"] for beat in beats] == [69, scene_pacing(75)["cut_seconds"]]
    p = basket(0, "2 phút")
    outline = p.source_screenplay.source_outline
    outline.scene_budgets = {outline.scenes[0].id: 10, outline.scenes[1].id: 110}
    p.source_screenplay.source_outline.scenes[0].action = OPEN[-1]
    assert develop(p, [""])[0] == [OPEN[-1]]


def test_one_sentence_with_visible_progress_is_not_a_bare_stop():
    p = basket(0, "7 phút")
    line = "Lan thử luồn nan, thấy nan kẹt rồi dừng tay."
    p.source_screenplay.source_outline.scenes[0].action = line
    assert develop(p, [""])[0] == [line]

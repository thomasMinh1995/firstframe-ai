import pytest

from app.application.outline_cuts import outline_cut_problem
from test_staging_scene_evidence import source, scene as row


def scene(text):
    return row(text, "Lan, Bà Hà")


@pytest.mark.parametrize("direction,ok", [
    ("phía vùng ánh sáng", True), ("nơi có ánh nắng", True),
    ("vùng khuất ánh sáng", False), ("phía vùng ánh nắng", True),
    ("bên trái rồi nhìn về phía sáng", False),
])
def test_actual_destination_of_second_action(direction, ok):
    ctx = source("Cảnh một, Lan chuyển khay đi rồi kéo ghế về phía sáng.")
    text = f"Lan dời khay ra xa. Lan kéo ghế về {direction}."
    assert (outline_cut_problem(ctx, [scene(text)]) is None) is ok


GIVE = "Lan đưa máy nghe nhạc cho mẹ."
STOP = "Nốt đàn đầu tiên vang lên."


@pytest.mark.parametrize("body,ok", [
    ("Bà Hà tự chọn nghe bản nhạc. Lan chạm lên màn hình.", False),
    ("Bà Hà tự chọn nghe bản nhạc bằng cách chạm ngón tay lên màn hình.", True),
    ("Bà Hà chuẩn bị nhấn nút phát.", False),
    ("Bà Hà chỉ nhìn màn hình.", False),
    ("Lan nhấn nút phát.", False),
    ("Bà Hà chưa chạm nút nghe.", False),
    ("Bà Hà bấm nút phát.", True),
    ("Bà Hà tự chọn nghe lại. Bà chạm vào màn hình.", True),
    ("Bà Hà bấm nút phát rồi bấm nút phát lần nữa.", False),
])
def test_explicit_listening_choice_before_sound(body, ok):
    ctx = source("Cảnh hai, Lan đưa máy nghe nhạc cho mẹ. Bà tự chọn nghe bản nhạc. Cắt ở nốt đàn đầu tiên vang lên.")
    assert (outline_cut_problem(ctx, [scene("Lan ngồi."), scene(f"{GIVE} {body} {STOP}")], target=2) is None) is ok


def test_playback_cannot_precede_transfer_or_leak_from_next_scene():
    ctx = source("Cảnh hai, Lan đưa máy nghe nhạc cho mẹ. Bà tự chọn nghe bản nhạc. Cắt ở nốt đàn đầu tiên vang lên.")
    play = "Bà Hà bấm nút phát."
    for left, right in [("Lan ngồi.", f"{play} {GIVE} {STOP}"), (play, f"{GIVE} {play} {STOP}")]:
        assert outline_cut_problem(ctx, [scene(left), scene(right)])


@pytest.mark.parametrize("join", [" và ", ", "])
def test_prop_state_before_named_speaker_is_not_a_new_actor(join):
    from app.application.scene_suggestions import _complete_cue
    from app.application.short_film_beats import _split_closing

    state, quote = "Chiếc cặp đã đóng nằm ở cạnh bàn", "Mai ghé nhé?"
    cue = state + join + "bà Hà cất tiếng hỏi"
    spoken = _complete_cue(cue, "Bà Hà", quote)
    assert spoken and spoken.count(quote) == 1
    for text in (spoken, cue + f': “{quote}”.'):
        before, line = _split_closing(text, quote, ["Bà Hà", "Lan"])
        assert before == [state + "."] and line.speaker == "Bà Hà"
    assert not _complete_cue(cue, "Lan", quote)
    assert not _complete_cue("Lan định hỏi và bà Hà cất tiếng hỏi", "Bà Hà", quote)


@pytest.mark.parametrize("location,ok", [("khỏi bàn", True), ("lên một chút", False)])
def test_long_noun_requires_actual_removal(location, ok):
    ctx = source("Cảnh một, Lan chuyển máy đi rồi kéo ghế về phía sáng.")
    text = f"Lan nhấc chiếc máy tính xách tay {location} rồi kéo ghế về phía sáng."
    assert (outline_cut_problem(ctx, [scene(text)]) is None) is ok


def test_cannot_omit_a_later_locked_scene():
    ctx = source("Cảnh ba dài 30 giây.")
    assert outline_cut_problem(ctx, [scene("Lan ngồi."), scene("Lan nhìn lên.")])


@pytest.mark.parametrize("in_link", [True, False])
def test_early_action_blocks_only_the_earlier_scene_in_repair(in_link):
    ctx = source("Cảnh hai, Lan đưa máy nghe nhạc cho mẹ. Bà tự chọn nghe bản nhạc. Cắt ở nốt đàn đầu tiên vang lên.")
    play = "Bà Hà tự bấm nút phát."
    first = scene("Lan ngồi." if in_link else play)
    last = scene(f"{GIVE} {play} {STOP}")
    last.id = "last"
    links = {first.id: play} if in_link else {}
    for target in (None, 1, 2):
        problem = outline_cut_problem(ctx, [first, last], target=target, transitions=links)
        assert (problem is None) == (target == 2)

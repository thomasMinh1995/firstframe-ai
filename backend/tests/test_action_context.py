"""Authored examples for context checks. No generation or replay fixtures."""
import pytest

from app.application.opening_activity import Opening
from app.application.outline_cuts import outline_cut_problem
from test_dialogue_before_action import BEGIN, NOD, QUESTION, RULE, SOUND
from test_staging_scene_evidence import scene, source


@pytest.mark.parametrize("line,ok", [
    ("Thư ngồi ở bàn sát kệ, hai tay thoăn thoắt gõ phím.", True),
    ("Thư gõ phím liên tục trên máy tính ở bàn sát kệ.", True),
    ("Thư ngồi gõ phím trên máy tính xách tay, ở bàn sát kệ.", True),
    ("Thư ngồi ở bàn sát kệ, hai tay gõ phím đều đặn.", True),
    ("Thư ngồi tại bàn sát kệ, tập trung gõ phím.", True),
    ("Thư gõ phím trên máy tính để ở bàn sát kệ.", True),
    ("Thư gõ phím trên máy tính đặt trên mặt bàn sát kệ.", True),
    ("Thư đang ngồi gõ phím, nhìn Hà ở bàn sát kệ.", False),
    ("Thư gõ phím trên máy tính ở bàn sát kệ khác.", False),
    ("Thư gõ phím trên chiếc máy tính cũ đặt ở bàn sát kệ.", True),
    ("Thư gõ phím bằng cả hai tay trên máy tính ở bàn sát kệ.", True),
    ("Thư gõ phím rồi đưa máy tính cho Hà ở bàn sát kệ.", False),
    ("Thư gõ phím ở bàn khác, máy tính ở bàn sát kệ.", False),
    ("Thư gõ phím bằng hai tay trên bàn phím rời ở bàn sát kệ.", True),
    ("Thư gõ phím trên máy tính của mình ở bàn sát kệ.", True),
    ("Thư gõ phím, rồi nhìn máy tính ở bàn sát kệ.", False),
    ("Thư gõ phím ở cửa sổ, máy tính ở bàn sát kệ.", False),
    ("Thư ngồi ở bàn sát kệ, vừa gõ phím vừa rà số liệu.", True),
    ("Thư ngồi ở bàn sát kệ, mắt dõi màn hình, hai tay gõ phím.", True),
    ("Thư gõ phím trên máy tính để Hà làm việc ở bàn sát kệ.", False),
    ("Thư gõ phím trên máy tính trong bếp gần bàn sát kệ.", False),
    ("Thư gõ phím trên máy tính của Hà đang ở bàn sát kệ.", False),
    ("Thư gõ phím trên máy tính mà Lan đặt ở bàn sát kệ.", False),
    ("Thư ngồi ở bàn sát kệ, Hà gõ phím.", False),
    ("Thư đang gõ phím, Hà đứng ở bàn sát kệ.", False),
    ("Thư ngồi ở bàn sát kệ, tay chưa gõ phím.", False),
    ("Thư gõ phím ở bàn khác rồi đứng ở bàn sát kệ.", False),
    ("Thư muốn gõ phím trên máy tính ở bàn sát kệ.", False),
    ("Thư gõ phím liên tục ở bàn sát kệ trong giấc mơ.", False),
    ("Thư ngồi ở bàn sát kệ, hai tay đặt trên bàn phím.", False),
    ("Thư gõ phím. Thư đến ngồi ở bàn sát kệ.", False),
    ("Thư ngồi ở bàn sát kệ, tay gõ phím?", False),
])
def test_workspace_is_part_of_the_same_activity(line, ok):
    assert Opening("Thư", "làm việc", "", "ở bàn sát kệ").matches(line) is ok


MOVE = "An nhấc chiếc giỏ mây sang bên trái."
NEXT = "An kéo ghế về phía phải."


@pytest.mark.parametrize("lead,ok", [
    ("An nắm hai quai giỏ mây rồi nhấc sang trái.", True),
    ("An nâng cả chiếc giỏ sang trái.", True),
    ("An nâng cả thân giỏ sang bên trái.", True),
    ("An nhấc tay cầm của giỏ sang trái.", False),
    ("An cầm quai giỏ, Hà nâng giỏ sang trái.", False),
    ("An nhấc quai giỏ sang trái.", False),
    ("An dời giỏ sang phải.", False),
    ("An nắm chặt hai bên giỏ rồi nâng sang bên trái.", True),
    ("An giữ hai cạnh của chiếc giỏ rồi nhấc sang trái.", True),
    ("An nắm quai của hộp đựng giỏ rồi nâng sang trái.", False),
    ("An nắm nắp giỏ rồi nhấc sang trái.", False),
    ("An nắm chặt lấy phần quai của chiếc giỏ rồi nhấc sang trái.", True),
    ("An cầm hai tay vào quai giỏ rồi nâng sang trái.", True),
    ("An cầm chiếc túi trong giỏ rồi nâng sang trái.", False),
    ("An nắm chắc hai quai giỏ rồi nâng sang trái.", True),
    ("An giữ hai mép ngoài của giỏ rồi nhấc sang trái.", True),
    ("An giữ hai đầu giỏ rồi nhấc sang trái.", True),
    ("An giữ quai túi đựng giỏ rồi nhấc sang trái.", False),
    ("An giữ nắp của giỏ rồi nhấc sang trái.", False),
    ("An giữ giỏ rồi chỉ nhấc quai giỏ sang trái.", False),
    ("An nắm hai bên quai giỏ rồi nhấc sang trái.", True),
    ("An giữ phần mép dưới đáy giỏ rồi nhấc sang trái.", True),
    ("An cầm túi đựng giỏ rồi nhấc sang trái.", False),
    ("An cầm mép vải ở đáy giỏ rồi dịch nó sang trái.", False),
    ("An giữ quai giỏ rồi nhấc quai giỏ sang trái.", False),
    ("An giữ chiếc giỏ rồi nhấc nó sang trái và dời giỏ sang trái.", False),
    ("An dời giỏ sang trái rồi nhấc chiếc giỏ sang trái.", False),
    (MOVE, True), ("An nâng giỏ mây sang trái.", True),
    ("An cầm giỏ mây rồi nhấc nó sang bên trái.", True),
    ("An nhấc giỏ mây lên.", False), ("An cầm giỏ mây bên trái.", False),
    ("An định nhấc giỏ mây sang trái.", False), ("An chưa nhấc giỏ mây sang trái.", False),
    ("An nhờ Hà nhấc giỏ mây sang trái.", False), ("Hà nâng giỏ mây sang trái.", False),
    ("An nhấc nắp giỏ sang trái.", False), ("An nhấc giỏ khác sang trái.", False),
    ("An nhấc thùng sang trái.", False), ("An nhấc giỏ mây sang phải.", False),
    ("An nhấc giỏ mây sang trái?", False), ("An nhấc giỏ mây sang trái nửa chừng.", False),
    (MOVE + " " + MOVE, False),
])
def test_displacement_before_second_beat(lead, ok):
    ctx = source("An dọn hàng.", "Cảnh hai, An dời giỏ sang trái rồi kéo ghế về phía phải.")
    def problem(first, second):
        return outline_cut_problem(ctx, [scene(first, "An, Hà"), scene(second, "An, Hà")])
    assert (not problem("An đến.", lead + " " + NEXT)) is ok
    if ok:
        assert problem("An đến.", NEXT + " " + lead)
        assert problem(lead, lead + " " + NEXT)
        assert problem("An đến.", lead + " " + NEXT.replace("phải", "trái"))


HAND = "Ông Hải giơ một tay lên."
CUE = "Ông Hải ra hiệu dừng."
CUT = "Lan bấm dừng theo dấu tay của ông."


@pytest.mark.parametrize("cue,ok", [
    (HAND + " " + CUE, True), (HAND + " Ông ra hiệu cho Lan bấm dừng.", True),
    ("Ông Hải giơ tay lên, ông ra hiệu dừng.", True),
    ("Ông Hải ra hiệu dừng bằng bàn tay.", True),
    ("Ông Hải dùng tay ra hiệu dừng.", True),
    ("Ông Hải giơ bàn tay phải lên. Ông ra hiệu đã xong.", True),
    ("Ông Hải ra hiệu bằng một bàn tay cho Lan dừng.", True),
    ("Ông Hải đưa tay lên, ra hiệu cho Lan bắt đầu.", False),
    ("Ông Hải giơ tay lên. Ông Hải bảo Lan ra hiệu dừng.", False),
    ("Ông Hải dùng tay ra hiệu không dừng.", False),
    ("Ông Hải giơ một tay lên ra hiệu.", True),
    ("Ông Hải ra hiệu bằng tay.", True),
    ("Ông Hải giơ một tay ra hiệu. Lan đọc tiếp.", False),
    ("Ông Hải giơ tay ra hiệu chờ.", False),
    ("Ông Hải giơ tay cao ngang vai, ra hiệu.", True),
    ("Ông Hải giơ tay về phía Lan để ra hiệu.", True),
    ("Ông Hải giơ tay nhưng Lan ra hiệu.", False),
    ("Ông Hải ra hiệu bắt đầu bằng tay.", False),
    ("Ông Hải giơ tay. Ông dùng tay đó ra hiệu dừng.", True),
    ("Ông Hải nhìn lên. Ông Hải giơ tay ra hiệu.", True),
    ("Ông Hải giơ tay rồi đợi Lan ra hiệu.", False),
    (HAND, False), (CUE, False), (CUE + " " + HAND, False),
    (HAND + " Lan ra hiệu dừng.", False), ("Lan giơ tay. " + CUE, False),
    (HAND + " Ông Hải không ra hiệu dừng.", False),
    (HAND + " Ông Hải định ra hiệu dừng.", False),
    (HAND + " Ông Hải ra hiệu dừng?", False),
    (HAND + " Ông Hải ra hiệu bắt đầu.", False),
    (HAND + " Lan nhìn đồng hồ. " + CUE, False),
    ("Ông Hải giơ tay ra hiệu chờ. " + CUE, False),
    ("Ông Hải nhờ Lan giơ tay. " + CUE, False),
])
def test_stop_needs_a_signal_after_the_performance(cue, ok):
    ctx = source("Lan tập đàn.", RULE + " Ông đánh đàn một lần. Cảnh kết khi " + CUT)
    def problem(body):
        return outline_cut_problem(ctx, [scene(QUESTION), scene(f"{NOD} {BEGIN} {body} {CUT}")])
    assert (not problem(f"{SOUND} {cue}")) is ok
    if ok:
        assert problem(f"{cue} {SOUND}")
        assert problem(f"{SOUND} {cue} {SOUND}")


@pytest.mark.parametrize("first,ok", [
    ("Bà Thư nâng quyển vở sang bên trái.", True),
    ("Bà Thư cầm cuốn vở rồi nhấc nó sang phải.", True),
    ("Bà Thư nâng chiếc hộp sang bên trái.", False),
    ("Bà Thư chỉ cầm cuốn vở.", False),
])
def test_first_motion_must_precede_the_obstacle(first, ok):
    from test_preparation_at_cut import page_problem
    assert (not page_problem(first)) is ok
    assert page_problem(first, early_shadow=True)

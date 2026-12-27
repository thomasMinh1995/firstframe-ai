"""Synthetic cases for the outline handoff. No replay text or generated responses."""
import pytest

from app.application.outline_cuts import outline_cut_problem
from test_motion_before_contact import FINISH, MOVE, NOTICE, OPENING, TASK, two_scenes
from test_staging_scene_evidence import scene, source


@pytest.mark.parametrize("lead,ok", [
    ("An nắm hai quai giỏ rồi nhấc nó sang trái.", True),
    ("An nắm chặt cả hai cạnh của chiếc giỏ rồi dịch nó sang trái.", True),
    ("An giữ hai bên thành giỏ rồi nâng nó sang trái.", True),
    ("An giữ hai mép ngoài của giỏ rồi nâng nó sang trái.", True),
    ("An giữ hai mép giỏ mây rồi nâng nó sang trái.", True),
    ("An nắm chắc phần thân của chiếc giỏ mây rồi nhấc nó sang trái.", True),
    ("An cầm phần đáy của chiếc giỏ rồi nhấc nó sang trái.", True),
    ("An cầm phần đáy hộp đựng giỏ rồi nhấc nó sang trái.", False),
    ("An giữ hai mép giỏ bên cạnh túi rồi nhấc nó sang trái.", False),
    ("An nắm hai quai giỏ và chiếc túi rồi nhấc nó sang trái.", False),
    ("An nắm hai quai giỏ rồi chỉ cho Mai nhấc nó sang trái.", False),
    ("An giữ hai bên giỏ rồi nhấc nó sang phải.", False),
    ("An giữ quai giỏ rồi nhấc nó sang trái.", False),
    ("An nắm nắp giỏ rồi nhấc nó sang trái.", False),
    ("An giữ hai quai túi đựng giỏ rồi nhấc nó sang trái.", False),
    ("An giữ hai mép vải ở đáy giỏ rồi dịch nó sang trái.", False),
    ("An giữ hai quai giỏ của chiếc túi rồi dịch nó sang trái.", False),
    ("An giữ hai quai giỏ rồi Hà nhấc nó sang trái.", False),
    ("An giữ hai quai giỏ rồi định nhấc nó sang trái.", False),
    ("An giữ hai quai giỏ rồi nhấc hai quai sang trái.", False),
    ("An giữ hai quai giỏ rồi nhấc nó lên.", False),
])
def test_bound_object(lead, ok):
    ctx = source("An dọn hàng.", "Cảnh hai, An dời giỏ sang trái rồi kéo ghế về phía phải.")
    def problem(text):
        return outline_cut_problem(ctx, [scene("An đến.", "An, Hà"), scene(text, "An, Hà")])
    end = "An kéo ghế sang phải."
    assert (not problem(lead + " " + end)) is ok
    if ok:
        assert problem(end + " " + lead)
        assert problem(lead + " " + lead + " " + end)


@pytest.mark.parametrize("line,ok", [
    ("Lan cúi xuống nhìn tay ba trên dây.", True),
    ("Lan quay lại nhìn thấy bàn tay ông Hải trên dây.", True),
    ("Lan ngẩng đầu lên, mắt nhìn tay ba trên dây.", True),
    ("Lan bước lại gần và cúi đầu nhìn tay ba trên dây.", True),
    ("Lan dừng bước nhìn tay ba trên dây.", True),
    ("Lan dịch lại gần, ánh mắt dõi theo tay ba trên dây.", True),
    ("Lan ra hiệu cho Mai cúi đầu nhìn tay ba trên dây.", False),
    ("Lan nghe Mai dừng bước nhìn tay ba trên dây.", False),
    ("Lan quay lại, Mai cúi đầu nhìn tay ba trên dây.", False),
    ("Lan định cúi xuống nhìn tay ba trên dây.", False),
    ("Lan bảo ông Hải cúi xuống nhìn tay ba trên dây.", False),
    ("Lan quay lại, Mai nhìn tay ba trên dây.", False),
    ("Lan cúi xuống nhìn dây trong tay mình.", False),
    ("Lan cúi xuống nhìn tay ba trên dây?", False),
    ("Lan không nhìn tay ba trên dây.", False),
])
def test_observation_in_same_beat(line, ok):
    ctx = two_scenes(NOTICE + TASK)
    def problem(text):
        return outline_cut_problem(ctx, [scene(OPENING), scene(text + " " + FINISH)], target=2)
    assert (not problem(line + " " + MOVE)) is ok
    if ok:
        assert problem(MOVE + " " + line)


@pytest.mark.parametrize("where,ok", [
    ("tới vùng nắng trên sàn", True), ("về phía có nắng", True),
    ("sang bên được nắng chiếu vào", True), ("sang chỗ ánh nắng rọi xuống", True),
    ("vào khoảng sáng trên nền nhà", True), ("về nơi ánh mặt trời chiếu xuống", True),
    ("ra chỗ nắng hắt qua cửa", True), ("vào vùng tối", False),
    ("ra xa vệt nắng", False), ("đến chỗ thiếu ánh sáng", False),
    ("về phía cửa sổ", False), ("ra khỏi vệt nắng", False),
    ("về phía không có nắng", False), ("sang phải rồi nhìn về phía sáng", False),
    ("sang chỗ tối, cạnh vệt nắng", False), ("sang bên tránh nắng", False),
])
def test_destination_in_movement_clause(where, ok):
    ctx = source("An dọn quán.", "Cảnh hai, An dời giỏ sang trái rồi kéo ghế về phía sáng.")
    rows = [scene("An đến.", "An"), scene(f"An dời giỏ sang trái. An kéo ghế {where}.", "An")]
    assert (not outline_cut_problem(ctx, rows)) is ok


@pytest.mark.parametrize("line,ok", [
    ("Lan bước lại gần rồi Lan đặt cốc xuống bàn.", True),
    ("Lan cúi xuống, Lan đặt cốc xuống bàn.", True),
    ("Lan đi tới và Lan đặt cốc xuống bàn.", True),
    ("Lan giữ nguyên tư thế cho đến khi Lan đặt cốc xuống bàn.", True),
    ("Lan đứng yên, sau đó Lan đặt cốc xuống bàn.", True),
    ("Lan giả vờ đi tới rồi Lan đặt cốc xuống bàn.", False),
    ("Lan sẽ đợi cho đến khi Lan đặt cốc xuống bàn.", False),
    ("Lan bước lại gần trước khi Lan đặt cốc xuống bàn.", False),
    ("Lan đứng lại nếu Lan đặt cốc xuống bàn.", False),
    ("Lan đặt cốc xuống bàn rồi Lan cúi xuống rồi Lan đặt cốc xuống bàn.", False),
    ("Lan nhắn rằng bước tới rồi Lan đặt cốc xuống bàn.", False),
    ("Lan chưa đặt cốc xuống bàn.", False),
    ("Lan định bước lại gần rồi Lan đặt cốc xuống bàn.", False),
    ("Lan kể rằng Lan bước lại gần rồi Lan đặt cốc xuống bàn.", False),
    ("Lan bước lại gần rồi Lan đặt cốc xuống bàn?", False),
    ("Lan bước lại gần rồi Lan đặt cốc xuống bàn và ngồi xuống.", False),
    ("Lan đặt cốc xuống bàn rồi Lan đặt cốc xuống bàn.", False),
    ("Lan đặt cốc xuống bàn. Lan bước lại gần rồi Lan đặt cốc xuống bàn.", False),
    ("Lan bước lại gần. Lan quay đi.", False),
])
def test_terminal_clause(line, ok):
    ctx = source("Lan dọn quán.", "Cảnh một dừng khi Lan đặt cốc xuống bàn.")
    assert (not outline_cut_problem(ctx, [scene(line, "Lan")])) is ok

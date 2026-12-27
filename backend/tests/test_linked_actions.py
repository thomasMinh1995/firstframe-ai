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
    ("An nắm chắc mép dưới của chiếc giỏ mây rồi nhấc nó sang trái.", True),
    ("An giữ chặt phần mép dưới đáy giỏ rồi nhấc nó sang trái.", True),
    ("An nắm lấy phần thân dưới của giỏ rồi dời nó sang trái.", True),
    ("An nắm lấy phần mép vải dưới đáy giỏ rồi dời nó sang trái.", False),
    ("An cầm phần đáy giỏ cùng hộp rồi nhấc nó sang trái.", False),
    ("An giữ chặt phần viền giỏ rồi dời nó sang trái.", True),
    ("An giữ phần viền của túi trong giỏ rồi dời nó sang trái.", False),
    ("An giữ hai mép giỏ đựng hộp rồi nâng nó sang trái.", False),
    ("An nắm chắc mép bên trái của chiếc giỏ rồi nhấc nó sang trái.", True),
    ("An giữ chặt cạnh phải giỏ rồi dời nó sang trái.", True),
    ("An nắm mép bên trái túi cạnh giỏ rồi nâng nó sang trái.", False),
    ("An nắm lấy góc sau giỏ rồi nhấc nó sang trái.", True),
    ("An giữ mép trước giỏ rồi nhấc nó sang trái.", True),
    ("An giữ cạnh bên của giỏ rồi nhấc nó sang trái.", True),
    ("An giữ hai quai giỏ lẫn túi rồi nhấc nó sang trái.", False),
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
    ("Lan chợt nhìn thấy ba vẫn giữ tay trên dây.", True),
    ("Lan nhích lại gần nhìn tay ba trên dây.", True),
    ("Lan bất ngờ quay đầu nhìn bàn tay ông Hải trên dây.", True),
    ("Lan quay đầu nghe Mai nhìn tay ba trên dây.", False),
    ("Lan đọc dòng chữ rồi nhìn tay ba trong giấc mơ.", False),
    ("Lan dừng bước nhìn tay ba trên dây.", True),
    ("Lan dịch lại gần, ánh mắt dõi theo tay ba trên dây.", True),
    ("Lan ra hiệu cho Mai cúi đầu nhìn tay ba trên dây.", False),
    ("Lan nghe Mai dừng bước nhìn tay ba trên dây.", False),
    ("Lan quay lại, Mai cúi đầu nhìn tay ba trên dây.", False),
    ("Lan ra hiệu cho ông Hải đứng dậy và cúi đầu nhìn tay ba trên dây.", False),
    ("Lan đứng nhìn ông Hải dừng lại rồi cúi đầu nhìn tay ba trên dây.", False),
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
    ("tới đầu bàn nơi có ánh nắng", True), ("vào vùng ánh đèn chiếu sáng", True),
    ("sang bên phải nơi không có nắng", False), ("về chỗ tối để tránh nắng", False),
    ("về phía mặt bàn đang có nắng", True), ("ra phía có vệt nắng", True),
    ("về phía góc sân ngập ánh nắng", True), ("tới mảng nắng bên cửa", True),
    ("từ góc tối sang chỗ có ánh sáng", True), ("từ trong nhà ra chỗ có nắng", True),
    ("ra chỗ không có ánh sáng", False),
    ("sang bên khuất nắng", False), ("vào chỗ không được nắng chiếu", False),
    ("về góc tối và nhìn ra chỗ nắng", False),
    ("vào khoảng sáng trên nền nhà", True), ("về nơi ánh mặt trời chiếu xuống", True),
    ("ra chỗ nắng hắt qua cửa", True), ("vào vùng tối", False),
    ("ra xa vệt nắng", False), ("đến chỗ thiếu ánh sáng", False),
    ("sang nơi nắng đã tắt", False), ("về phía ánh mặt trời giả trên tranh", False),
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
    ("Lan dự định bước tới rồi Lan đặt cốc xuống bàn.", False),
    ("Lan dừng lại, Lan đặt cốc xuống bàn rồi Lan đặt cốc xuống bàn.", False),
    ("Lan nhìn Mai đặt cốc xuống bàn rồi Lan đặt cốc xuống bàn.", False),
    ("Lan bước lại gần trước khi Lan đặt cốc xuống bàn.", False),
    ("Lan đứng lại nếu Lan đặt cốc xuống bàn.", False),
    ("Lan đặt cốc xuống bàn rồi Lan cúi xuống rồi Lan đặt cốc xuống bàn.", False),
    ("Lan nhắn rằng bước tới rồi Lan đặt cốc xuống bàn.", False),
    ("Lan đang mơ mình bước vào quán rồi Lan đặt cốc xuống bàn.", False),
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
    assert (not outline_cut_problem(ctx, [scene(line, "Lan, Mai")])) is ok


@pytest.mark.parametrize("line,ok", [
    ("Lan đưa hộp xuống, chiếc hộp vừa chạm mặt kệ.", True),
    ("Lan nghiêng người đúng lúc hộp vừa chạm mặt kệ.", True),
    ("Lan nhìn theo đến khi hộp vừa chạm mặt kệ.", True),
    ("Lan hạ tay, lúc này hộp vừa chạm mặt kệ.", True),
    ("Lan giữ yên tay, đáy hộp vừa chạm mặt kệ.", True),
    ("Lan hạ tay xuống cho tới khi đáy chiếc hộp vừa chạm mặt kệ.", True),
    ("Lan cúi xuống, mép hộp vừa chạm mặt kệ.", True),
    ("Lan cúi xuống, góc bên trái hộp vừa chạm mặt kệ.", True),
    ("Lan cúi xuống, mép túi cạnh hộp vừa chạm mặt kệ.", False),
    ("Lan nâng tay rồi hạ hộp vừa chạm mặt kệ.", True),
    ("Lan cúi xuống và đặt hộp vừa chạm mặt kệ.", True),
    ("Lan đứng thẳng và mong hộp vừa chạm mặt kệ.", False),
    ("Lan cúi xuống và chưa hạ hộp vừa chạm mặt kệ.", False),
    ("Lan hạ tay, nắp hộp vừa chạm mặt kệ.", False),
    ("Lan lùi lại, miếng vải dưới đáy hộp vừa chạm mặt kệ.", False),
    ("Lan lùi lại, trước khi hộp vừa chạm mặt kệ.", False),
    ("Lan tưởng tượng chiếc hộp vừa chạm mặt kệ.", False),
    ("Lan bước tới trước khi hộp vừa chạm mặt kệ.", False),
    ("Lan nâng tay khi hộp vừa chạm mặt kệ rồi quay đi.", False),
    ("Lan hạ hộp lên kệ. Lan lùi lại, hộp vừa chạm mặt kệ.", False),
])
def test_end_contact(line, ok):
    ctx = source("Lan dọn quán.", "Cảnh một dừng khi hộp vừa chạm mặt kệ.")
    assert (not outline_cut_problem(ctx, [scene(line, "Lan")])) is ok

"""Evidence of placing an object before the hand leaves it."""
import pytest

from app.application.outline_cuts import outline_cut_problem, repeats_placement
from app.application.scene_suggestions import before_cut, cut_sentence
from test_staging_scene_evidence import scene, source


CUT = "Lan buông tay khỏi khay trà đã đặt trước mẹ."
AGAIN = "Lan đặt khay trà trước mẹ. Lan nâng khay trà."


@pytest.mark.parametrize("placement,ok", [
    ("Lan đặt khay trà trước mặt mẹ.", True), ("Lan nhấc khay trà rồi đặt khay trà trước mẹ.", True),
    ("Lan nhấc khay đầy trà rồi đưa về phía mẹ.", False), ("Lan nhấc khay đầy trà. Lan đặt cốc trước mẹ.", False),
    ("Lan nhấc khay đầy trà. Lan đặt khay trà trước mẹ.", True), ("Lan nhấc khay bánh.", True),
    ("Lan nhấc khay trà và", False), ("Lan nhấc khay trà.", False),
    ("Lan nhấc khay trà. Bà Hà đặt khay trà trước mẹ.", False), ("Lan nhấc khay trà. Lan đặt khay trà trước bố.", False),
    ("Lan nhấc khay trà. Lan định đặt khay trà trước mẹ.", False),
    (AGAIN, False), (AGAIN + " Lan đặt nó xuống trước mẹ.", True),
    ("Lan nhấc khay trà rồi đặt khay trà trước mẹ trước khi", True), ("Lan nhấc khay trà trước khi", False),
    ("Lan cầm một khay trà đầy và đưa về phía mẹ.", False), ("Lan cầm lấy khay trà rồi đưa qua.", False),
    ("Lan cầm khay trà rồi đưa đến và đặt nó trước mẹ.", True), ("Lan cầm khay bánh rồi đưa qua.", True),
    ("Lan định cầm khay trà và đưa đi.", True), ("Bà Hà cầm khay trà và đưa tới.", True),
    *[(f"Lan cầm khay trà{move}.{end}", ok) for move in (" đưa tới", " vừa pha và đưa một phần về phía mẹ")
      for end, ok in [("", False), (" Lan hạ khay trà trước mẹ.", True), (" Lan đặt khay bánh trước mẹ.", False),
                      (" Bà Hà hạ khay trà trước mẹ.", False), (" Lan đặt khay trà trước bố.", False)]],
    ("Lan cầm khay trà đưa về phía mẹ rồi đặt nó xuống trước mẹ.", True),
    ("Lan cầm khay trà đưa qua mẹ. Bà Hà đặt nó trước mẹ.", False),
])
def test_release_state_is_not_a_placement_after_a_lift(placement, ok):
    row = scene(placement + " " + (CUT[4:] if placement.endswith((" và", " trước khi")) else CUT), "Lan, Bà Hà")
    assert (outline_cut_problem(source("Lan đưa khay trà về phía mẹ.", "Dừng khi " + CUT), [row]) is None) is ok


@pytest.mark.parametrize("pair", ["Hai người đồng thời", "Lan và bà Tâm cùng", "Hai mẹ con cùng"])
def test_a_stable_end_state_needs_a_placement_after_the_joint_lift(pair):
    cut = "Kệ đã đứng vững trong phòng và hai người buông tay."
    ctx = source("Hai người chuyển kệ.", "Dừng khi " + cut)
    lift = f"{pair} nhấc bổng kệ lên"
    for end in [".", ". Họ đặt đáy túi xuống.", ". Họ đỡ đáy kệ.", " rồi đặt túi xuống.", " rồi định đặt xuống.",
                ". Họ hạ kệ một chút.", ". Họ hạ kệ xuống nửa chừng.", " rồi hạ xuống một chút.",
                ". Họ hạ kệ xuống được một chút.", ". Họ hạ kệ được nửa đường.", " rồi hạ xuống được một đoạn.",
                ". Họ hạ đáy kệ một chút.", ". Họ đặt đáy kệ khác xuống.", ". Họ nhấc túi lên rồi đặt xuống."]:
        assert outline_cut_problem(ctx, [scene(f"{lift}{end} {cut}")])
    for end in [". Họ đặt kệ xuống.", ". Họ đặt đáy kệ xuống sàn.", ". Họ đặt đáy kệ gỗ xuống.", " rồi đặt xuống nền phòng.", " rồi mang vào đặt xuống nền phòng."]:
        assert not outline_cut_problem(ctx, [scene(f"{lift}{end} {cut}")])

TIE = "Lan gọi bà Hà là mẹ. Bà Hà gọi Lan là con."
LIFT = "Lan nhấc khay trà lên."
PLACE = "Lan đặt khay trà vào vị trí trước mặt bà Hà."


def check(line, *, cast="Lan, Bà Hà", tie=TIE, idea="Lan chuẩn bị trà."):
    ctx = source(idea, tie, f"Dừng khi {CUT}")
    return outline_cut_problem(ctx, [scene(line + " " + CUT, cast)])


@pytest.mark.parametrize("placement", [
    PLACE, *[f"Lan đặt khay trà xuống {where}trước mặt bà Hà." for where in ("", "vị trí ", "đúng vị trí ")],
    *[f"Lan hạ khay trà vào {v}vị trí trước mẹ." for v in ("", "đúng ")], "Lan hạ khay trà trước bà Hà.",
    "Lan đặt khay trà trước mặt mẹ.", "Lan đặt chiếc khay trà trước mặt bà Hà.",
])
def test_the_same_named_addressee_is_valid_only_when_bound_by_the_brief(placement):
    assert not check(LIFT + " " + placement)


@pytest.mark.parametrize("connector", [" và ", " rồi ", ". Lan "])
def test_named_destination_in_one_continuous_movement(connector):
    one = "Lan nhấc khay trà đã pha" + connector + "đặt khay trà vào vị trí trước mặt bà Hà."
    assert not check(one)


@pytest.mark.parametrize("line", [
    "Lan không đặt khay trà trước bà Hà.", "Lan định đặt khay trà trước mẹ.",
    "Lan hỏi mẹ có muốn đặt khay trà trước bà Hà không.",
    "Lan nhìn bà Hà đặt khay trà trước mặt mẹ.", "Bà Hà đặt khay trà vào vị trí trước mẹ.",
    "Lan đặt khay trà trước mặt bà Nga.", *[PLACE.replace("bà Hà", "bố").replace("vào", v) for v in ("vào", "xuống đúng")],
    "Lan đặt khay bánh vào vị trí trước mặt bà Hà.", "Lan đưa khay trà về phía mẹ.",
    "Lan hạ khay trà xuống dưới chân mẹ.", "Lan đặt khay trà vào vị trí trước mặt mẹ Lan khác.",
    PLACE + " Lan nâng khay trà. Bà Hà đặt khay trà trước mẹ.",
    PLACE + " Lan lại nhấc khay trà.", "Lan định nhấc chén rồi muốn đặt khay trà trước mẹ.",
])
def test_identity_intent_and_last_lift_are_still_enforced(line):
    assert check(f"{LIFT} {line}")


@pytest.mark.parametrize("cast,tie", [
    ("Lan, Bà Hà", "Lan mang trà vào."), ("Lan, Bà Hà", "Lan gọi bà khác là mẹ."),
    ("Lan, Bà Hà", "Bà Hà gọi Lan là mẹ."), ("Lan, Bà Hà", "Lan gọi bà Hà là cô."),
    ("", "Lan mang trà vào."), ("", "Bà Hà, mẹ Lan, và bà Thu, mẹ Lan, tới."),
    ("Lan, Bà Lựu", TIE), ("Lan, Bà Hà, Bà Lựu", TIE),
])
def test_two_arbitrary_names_are_not_proof_of_parentage(cast, tie):
    assert check(f"{LIFT} {PLACE}", cast=cast, tie=tie)


@pytest.mark.parametrize("cast", ["Lan, Bà Hà", ""])
@pytest.mark.parametrize("role", ["Lan gọi mẹ là mẹ và bà Hà gọi Lan là con.", TIE])
def test_when_the_idea_itself_identifies_the_mother(role, cast):
    assert not check(f"{LIFT} {PLACE}", cast=cast, tie=role, idea="Bà Hà, mẹ Lan, ngồi cạnh bàn.")


def near(action, solo="Lan"):
    cut = "Lan đặt chiếc nắp cạnh khay."
    ctx = source("Lan nhấc nắp lên và nhìn khay.", f"Cảnh một chỉ có Lan và dừng khi {cut}")
    row = scene(f"Lan nhấc nắp. {action} Lan nhìn khay. {cut}", solo)
    return outline_cut_problem(ctx, [row], target=1)


@pytest.mark.parametrize("earlier", [
    "Cô đặt chiếc nắp sang bên cạnh khay.", "Lan hạ nắp sang cạnh khay.",
    "Chiếc nắp được đặt bên cạnh khay.", "Cô đặt nắp xuống bên cạnh khay.",
    "Nắp được hạ sang bên cạnh khay bởi Lan.", "Lan đặt nắp sang cạnh khay trà.",
    "Lan đặt nắp cạnh khay, tay chưa rời nắp.", "Lan đặt nắp xuống cạnh khay, rồi đặt cốc khác lên khay.",
    "Nắp được đặt xuống cạnh khay trà.", "Chiếc nắp được hạ cạnh khay.",
    "Lan đặt nắp xuống cạnh khay.", "Cô đặt nắp cạnh khay.",
    "Lan nhẹ nhàng hạ nắp xuống cạnh khay.", "Lan đặt chiếc nắp cạnh khay trà.",
])
def test_do_not_repeat_a_completed_placement_before_the_cut(earlier):
    assert near(earlier)


@pytest.mark.parametrize("destination", ["bên cạnh", "sang cạnh", "sang bên cạnh", "xuống sát cạnh"])
def test_the_saved_scene_must_not_have_already_reached_its_cut(destination):
    stop = f"Cô đặt chiếc nắp {destination} khay."
    ctx = source("Lan nhấc nắp, quan sát khay rồi mới đặt nắp.", f"Cảnh một chỉ có Lan và dừng khi {stop}")
    for earlier, blocked in [("Cô đặt nắp cạnh khay.", True), ("Cô chuẩn bị đặt nắp cạnh khay.", False)]:
        row = scene(f"Lan nhấc nắp. {earlier} Lan nhìn khay. {stop}", "Lan")
        assert bool(outline_cut_problem(ctx, [row], target=1)) == blocked


@pytest.mark.parametrize("preparation", [
    "Lan định hạ nắp sang bên cạnh khay.", "Lan đặt nắp sang bên cạnh đĩa.",
    "Lan đặt cốc sang bên cạnh khay.", "Lan chỉ đưa nắp sang bên cạnh khay.",
    "Lan đặt nắp sang bên cạnh khay khác.", "Lan đặt nắp sang cạnh khay trà khác.",
    "Lan đặt nắp sang bên cạnh khay được không?", "Nắp được đặt sang bên cạnh khay bởi Hà.",
    "Lan đặt nắp sang cạnh khay thứ hai.", "Hà đặt nắp sang cạnh khay.",
    "Lan đặt nắp sang bên cạnh khay?", "Lan đặt nắp sang bên cạnh khay à?",
    "Lan đặt nắp sang bên cạnh khay nhé?", "Lan đặt nắp bên cạnh khay được chứ?",
    "Nắp chưa được đặt cạnh khay.", "Nắp sắp được đặt xuống cạnh khay.",
    "Lan định đặt nắp cạnh khay.", "Các ngón tay chuẩn bị đặt nắp sát cạnh khay.",
    "Cốc được đặt xuống cạnh khay.", "Nắp được đặt xuống cạnh đĩa.",
    "Lan nhìn chiếc nắp cạnh khay.", "Lan nghĩ về chiếc nắp được đặt cạnh khay.",
])
def test_preparing_to_place_or_placing_something_else_is_not_a_repeat(preparation):
    assert not near(preparation)


def test_placing_at_a_window_does_not_repeat_the_door_cut():
    stop = "Lan đặt túi cạnh cửa."
    ctx = source("Lan mang túi vào phòng.", f"Cảnh một chỉ có Lan và dừng khi {stop}")
    row = scene(f"Lan đặt túi sang bên cạnh cửa sổ. Lan cầm túi lên. {stop}", "Lan")
    assert not outline_cut_problem(ctx, [row], target=1)


@pytest.mark.parametrize("line", [
    PLACE + " Lan nâng khay trà. Lan đặt khay trà trước mẹ.",
    "Lan đặt khay trà trước mẹ thật nhẹ nhàng.", "Lan đặt khay trà trước mặt bà Hà một cách chậm rãi.",
    "Lan vừa đặt khay trà xuống trước mặt mẹ.",
])
def test_recipient_remains_identifiable_with_a_manner_modifier(line):
    assert not check(f"{LIFT} {line}")


@pytest.mark.parametrize("link,ok", [
    ("khỏi khay trà.", True), ("ra khỏi thành chiếc khay trà.", True), ("khỏi khay bánh.", False),
    ("khỏi khay đặt trước mẹ.", True), ("khỏi khay bánh đặt trước mẹ.", False), ("khỏi khay đặt trước bố.", False),
    ("khỏi khay trà đặt trước bố.", False), ("khỏi khay trà vừa đặt trước mặt mẹ.", True),
    ("rạ khởi thành khay trà.", False), ("khỏi khay.", False),
])
def test_release_must_still_identify_the_placed_object(link, ok):
    row = scene(f"{LIFT} Lan đặt khay trà trước mẹ. Lan buông tay {link}", "Lan, Bà Hà")
    assert (outline_cut_problem(source("Lan chuẩn bị trà.", "Dừng khi " + CUT), [row]) is None) is ok


@pytest.mark.parametrize("line,ok", [
    ("Lan cúi người và đặt hộp xuống cạnh cửa.", True), ("Lan khom lưng rồi đặt hộp xuống cạnh cửa.", True),
    ("Hà cúi người và đặt hộp xuống cạnh cửa.", False), ("Lan cúi người và định đặt hộp xuống cạnh cửa.", False),
    ("Lan cúi người và đặt túi xuống cạnh cửa.", False), ("Lan cúi người và đặt hộp xuống cạnh bàn.", False),
])
def test_a_repaired_placement_inherits_its_actor_and_keeps_the_preparation(line, ok):
    stop = "cô đặt hộp xuống cạnh cửa, hai tay còn giữ hộp"
    row = scene(line, "Lan")
    parts = ["Lan giữ hộp.", line, "Hai tay Lan giữ hai bên hộp."]
    assert cut_sentence(parts, stop, allow_partial=True, scene=row) == (1 if ok else None)
    assert repeats_placement(line, stop, row) == ok
    if ok:
        lead = line.split(" và ")[0].split(" rồi ")[0]
        assert before_cut(parts, 1, stop, row) == [parts[0], lead + "."]


@pytest.mark.parametrize("move,ok", [
    ("Lan đặt khay trà xuống sàn", False), ("Lan đặt khay trà vừa pha xuống bàn", False),
    ("Lan hạ khay trà xuống kệ", True), ("Lan đặt khay trà lên mặt kệ", True),
    ("Lan đặt khay trà xuống trước mẹ rồi nhấc cốc", True), ("Lan đặt khay trà lên kệ trước bố rồi bước tới", False),
    ("Lan đặt khay trà lên kệ bên cạnh", False), ("Lan định đặt khay trà xuống sàn", True),
    ("Lan đặt khay bánh lên sàn", True), ("Lan nhấc khay trà. Lan hạ khay trà xuống kệ", True),
    ("Lan đặt khay trà lên kệ trước mẹ. Lan đặt khay trà lên bàn", False),
    ("Lan đặt khay trà lên bàn trước mẹ. Lan hạ khay trà xuống kệ", True),
    ("Lan nhấc khay trà. Bà Hà đặt khay trà lên kệ", False), ("Lan hạ khay trà lên mặt bàn", False),
    ("Lan không đặt khay trà lên bàn", True), ("Lan đặt khay trà vừa pha lên kệ", True),
    ("Lan nhấc khay trà. Lan đặt khay trà đó xuống trên kệ", True), ("Lan hạ khay trà đó xuống sàn", False),
    ("Lan nhấc khay trà. Lan đặt khay trà đó lên bàn", False), ("Lan hạ khay trà đó lên kệ trước bố rồi bước tới", False),
])
@pytest.mark.parametrize("join", [". Lan ", " trước khi "])
def test_last_placement_respects_the_surface_specified_at_the_cut(move, ok, join):
    row = scene(f"Lan đặt khay trà trước mẹ. {move} trước mẹ{join}{CUT[4:]}", "Lan, Bà Hà")
    ctx = source("Lan chuẩn bị trà.", f"Dừng khi {CUT} Hai khay còn trên kệ và chưa ai uống.")
    assert (outline_cut_problem(ctx, [row]) is None) is ok


@pytest.mark.parametrize("state,ok", [
    ("Ba khay vẫn ở trên kệ.", False), ("Khay trà còn trên mặt kệ.", False), ("Các khay vẫn trên kệ.", False),
    ("Hai cốc còn trên kệ.", True), ("Khay bánh còn trên kệ.", True), ("Khay trà còn trên bàn.", True),
])
def test_surface_belongs_to_the_named_object(state, ok):
    ctx = source("Lan chuẩn bị trà.", f"Dừng khi {CUT} {state}")
    assert (outline_cut_problem(ctx, [scene(f"Lan đặt khay trà lên bàn trước mẹ. {CUT}")]) is None) is ok


PORTION = "Lan chia trà vào hai khay có sẵn."
SEND = "Lan đưa một phần về phía mẹ."


@pytest.mark.parametrize("lead", [SEND, f"Bà Hà giữ lấy mép khay trà khi {SEND}"])
@pytest.mark.parametrize("after,ok", [
    ("", False), ("Lan hạ khay trà trước mặt mẹ.", True), ("Lan đặt khay trà xuống trước mẹ.", True),
    ("Lan định đặt khay trà trước mẹ.", False), ("Bà Hà đặt khay trà trước mẹ.", False),
    ("Lan đặt khay trà trên bàn trước mẹ.", False), ("Lan đặt khay trà trên kệ trước mẹ.", True),
    ("Lan đặt khay trà trước bố.", False), ("Lan đặt khay bánh trước mẹ.", False),
])
def test_portion_moved_to_recipient_requires_placement(lead, after, ok):
    row = scene(f"{PORTION} Lan đặt khay trà trước mẹ. {lead} {after} {CUT}", "Lan, Bà Hà")
    rules = source("Lan chia trà vào hai khay và đưa một phần về phía mẹ.", f"Dừng khi {CUT} Hai khay còn trên kệ.")
    assert (outline_cut_problem(rules, [row]) is None) is ok


@pytest.mark.parametrize("line", [
    "Lan định đưa một phần về phía mẹ.", "Lan đưa một phần bánh về phía mẹ.",
    "Bà Hà đưa một phần về phía Lan.", "Lan hỏi xem có nên đưa một phần về phía mẹ.",
])
def test_another_portion_or_intention_does_not_invalidate_an_existing_placement(line):
    row = scene(f"{PORTION} Lan đặt khay trà trước mẹ. {line} {CUT}", "Lan, Bà Hà")
    assert not outline_cut_problem(source(PORTION, f"Dừng khi {CUT}"), [row])


LID = "Lan nhấc chiếc nắp hộp lên khỏi bàn."
CUT_LID = "Lan đặt nắp hộp cạnh giỏ."


@pytest.mark.parametrize("later,ok", [
    ("Lan nhấc nắp hộp lên.", False), ("Lan nhấc nắp hộp.", False),
    ("Lan nhấc nắp hộp cao hơn.", True), ("Lan đặt nắp hộp lên ghế. Lan nhấc nắp hộp.", True),
    ("Lan không đặt nắp hộp lên bàn. Lan nhấc nắp hộp.", False),
    ("Lan đặt nắp ấm lên bàn. Lan nhấc nắp hộp.", False),
    ("Lan nhấc nắp hộp khác lên.", True), ("Lan định nhấc nắp hộp.", True),
    ("Lan nhấc nắp hộp lên thêm một chút.", True),
    ("Lan đặt nắp hộp xuống bàn. Lan nhấc nắp hộp.", True),
    ("Lan hạ nắp hộp xuống một chút. Lan nhấc nắp hộp.", False),
    ("Lan nhấc nắp hộp khỏi bàn.", False),
    ("Lan cầm quai nắp hộp và nhấc nó lên khỏi bàn.", False),
    ("Lan đặt nắp hộp lên bàn. Lan nhấc nắp hộp khỏi bàn.", True),
    ("Lan đặt nắp hộp lên ghế. Lan nhấc nắp hộp khỏi bàn.", False),
    ("Lan đặt nắp ấm lên bàn. Lan nhấc nắp hộp khỏi bàn.", False),
    ("Lan chưa đặt nắp hộp lên bàn. Lan nhấc nắp hộp khỏi bàn.", False),
    ("Lan nhấc nắp ấm lên khỏi bàn.", True), ("Lan nhấc nắp hộp lên cao.", True),
    ("Lan cầm quai túi và nhấc nó lên khỏi bàn.", True), ("Lan không nhấc nắp hộp khỏi bàn.", True),
    ("Lan nhìn quai nắp hộp.", True), ("Lan nhấc nắp hộp khác lên khỏi bàn.", True),
])
@pytest.mark.parametrize("cut", [
    "Lan đặt nắp hộp sang bên cạnh giỏ.", "Lan đặt nắp hộp sang cạnh giỏ.",
    CUT_LID, "Lan đặt nắp hộp xuống cạnh giỏ.", "Lan đặt nắp hộp xuống sát cạnh giỏ.",
])
def test_one_object_cannot_leave_the_same_surface_twice(later, ok, cut):
    row = scene(f"{LID} Lan nhìn vào hộp. {later} {cut}", "Lan")
    ctx = source("Lan nhấc nắp hộp, nhìn vào hộp.", f"Cảnh một chỉ có Lan và dừng khi {cut}", "Cảnh hai Lan ngồi.")
    scenes = [row, scene("Lan ngồi.", "Lan")]
    assert (outline_cut_problem(ctx, scenes, target=1) is None) is ok
    assert not outline_cut_problem(ctx, scenes, target=2)


@pytest.mark.parametrize("other,ok", [
    ("Lan chia cà phê vào hai khay có sẵn.", True), ("Lan sắp chia trà vào hai khay có sẵn.", True),
    ("Lan chia trà vào hai hộp có sẵn.", True), ("Lan chia trà vào hai khay có sẵn.", False),
    ("Bà Hà chia trà vào hai khay có sẵn.", True), ("Lan chia trà vào hai khay khác.", True),
])
def test_portion_is_bound_to_the_actor_contents_and_container(other, ok):
    row = scene(f"Lan đặt khay trà trước mẹ. {other} {SEND} {CUT}", "Lan, Bà Hà")
    assert (outline_cut_problem(source(PORTION, f"Dừng khi {CUT}"), [row]) is None) is ok


@pytest.mark.parametrize("put", [
    "Lan hạ nắp hộp trở lại lên bàn.", "Lan đặt nắp hộp xuống bàn.",
    "Lan đặt nắp hộp lên trên mặt bàn.", "Lan đặt lại chiếc nắp hộp lên bàn.",
])
def test_return_to_the_original_surface_resets_the_lift(put):
    row = scene(f"{LID} {put} {LID} {CUT_LID}", "Lan")
    ctx = source("Lan mở hộp.", f"Cảnh một chỉ có Lan và dừng khi {CUT_LID}", "Cảnh hai Lan ngồi.")
    assert not outline_cut_problem(ctx, [row, scene("Lan ngồi.", "Lan")], target=1)


@pytest.mark.parametrize("first, middle, second, valid", [
    ("Bình nhấc khay gỗ trên bàn đá.", "", "Bình nhấc khay lên khỏi bàn.", False),
    ("Bình nhấc khay trên bàn.", "", "Bình cầm quai khay rồi nhấc khay lên khỏi bàn.", False),
    ("Bình nhấc khay trên bàn.", "", "Bình nhấc khay lần nữa.", False),
    ("Bình nhấc khay.", "", "Bình nhấc lại khay lên.", False),
    ("Bình nhấc khay trên bàn.", "Bình hạ khay xuống ghế.", "Bình nhấc khay khỏi ghế.", True),
    ("Bình nhấc khay trên bàn.", "Bình hạ khay xuống một chút.", "Bình nhấc khay khỏi bàn.", False),
    ("Bình nhấc khay trên bàn.", "Bình hạ khay xuống bàn.", "Bình nhấc khay khỏi bàn.", True),
    ("Bình nhấc khay trên bàn.", "", "Bình nâng khay lên cao hơn.", True),
    ("Bình định nhấc khay trên bàn.", "", "Bình nhấc khay khỏi bàn.", True),
    ("Bình nhấc khay khác trên bàn.", "", "Bình nhấc khay khỏi bàn.", True),
    ("Bình nhấc khay trên bàn.", "Bình đặt đĩa xuống bàn.", "Bình nhấc khay.", False),
    ("Bình nhấc khay trên bàn.", "Bình đặt khay cạnh đĩa.", "Bình nhấc khay.", True),
])
def test_lift_without_explicit_departure(first, middle, second, valid):
    cut = "Bình đặt khay cạnh ghế."
    ctx = source("Bình soạn đồ.", f"Cảnh một chỉ có Bình và dừng khi {cut}")
    row = scene(" ".join(filter(None, [first, middle, second, cut])), "Bình")
    assert (outline_cut_problem(ctx, [row]) is None) is valid

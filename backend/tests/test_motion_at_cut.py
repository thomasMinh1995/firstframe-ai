"""An earlier wrong move is not erased by a correct last sentence."""
from types import SimpleNamespace
from uuid import uuid4

import pytest
from app.application.scene_sequence import SequenceViolation
from app.application.screenplay_writing import _scene_order_error
from app.api.schemas.projects import Scene
from test_staging_scene_evidence import scene, source
from app.application.outline_cuts import outline_cut_problem

STOP = "An buông tay khỏi bình nước đã đặt trước mẹ."
CARRY = "An đưa bình nước vừa rót về phía mẹ."
READY = "An đặt bình nước xuống trước mẹ."
RULE = source("An rót nước. Bà Nhàn, mẹ An, ngồi xuống.", "Dừng khi " + STOP)


def single(text):
    return scene(text + " " + STOP, "An, Bà Nhàn")


@pytest.mark.parametrize("text", [
    CARRY, READY + " " + CARRY, "An đang đưa bình nước về phía mẹ.",
    CARRY + " Bà Nhàn đặt bình nước trước mẹ.", CARRY + " An đặt bình sữa trước mẹ.",
    CARRY + " An hạ bình nước trước bố.", CARRY + " An định hạ bình nước trước mẹ.",
    CARRY + " An không đặt bình nước trước mẹ.", CARRY + ' An kể “An đã đặt bình nước trước mẹ.”',
    CARRY + " An hạ bình nước xuống một chút.", CARRY + " Bình nước nằm trước mẹ.",
    CARRY + " An nhìn bà Nhàn, bà Nhàn hạ bình nước trước mẹ.",
    CARRY + " An nói rằng đã đặt bình nước trước mẹ.", CARRY + " An đặt bình nước trước mẹ rồi lại đưa bình nước tới mẹ.",
    "An đưa bình nước về phía mẹ sau khi đặt bình nước trước mẹ.",
    "An đưa bình nước về phía bố. " + READY,
    CARRY + " " + READY + " An đẩy bình nước ra xa mẹ.",
    CARRY + " " + READY + " Bà Nhàn hạ bình nước xuống trước mẹ.",
    CARRY + " " + READY + " An lại nhấc nó lên.", CARRY + " " + READY + " Bà Nhàn nhấc nó lên.",
    CARRY + " Bà Nhàn đặt bình nước trước mẹ. " + READY, CARRY + " " + READY + " An đẩy nó đi.",
])
def test_requires_the_final_approach_to_end_in_an_actual_placement(text):
    decisions = []
    assert outline_cut_problem(RULE, [single(text)], decisions=decisions)
    assert decisions[-1].verdict == "FAIL" and decisions[-1].scene == 1
    assert decisions[-1].evidence in text and decisions[-1].requirement in STOP


@pytest.mark.parametrize("text", [
    CARRY + " " + READY, CARRY + " An nhìn bà Nhàn rồi đặt bình nước trước mẹ.",
    CARRY + " An hạ bình nước xuống trước mặt bà Nhàn.", "An đưa bình nước tới mẹ rồi đặt nó trước mẹ.",
    "An đưa bình nước về phía mẹ và hạ xuống trước mẹ.",
    CARRY + " An đặt bình nước trước mẹ trong khi bà Nhàn xếp tờ báo.",
    "An đưa bình nước tới bà Nhàn rồi đặt bình nước đó trước mặt mẹ thật nhẹ nhàng.",
    "An đặt bình nước trước mẹ sau khi đưa bình nước về phía mẹ.",
    CARRY + " An nói xong rồi đặt bình nước trước mẹ.", CARRY + " An nhấc bình nước lên rồi đặt nó trước mẹ.",
    CARRY + " Trong khi bà Nhàn ngồi, An đặt bình nước trước mẹ.",
    "An đưa bình nước tới bàn trước mặt mẹ. " + READY,
    CARRY + " " + READY + " An cầm khăn rồi nhấc nó lên.",
])
def test_complete_placement_can_share_a_sentence_or_follow_a_gesture(text):
    decisions = []
    assert not outline_cut_problem(RULE, [single(text)], decisions=decisions)
    assert decisions and decisions[-1].verdict == "PASS"
    assert decisions[-1].evidence in text


@pytest.mark.parametrize("note", [
    "An định đưa bình nước về phía mẹ.", "An đưa bình sữa về phía mẹ.",
    "Bà Nhàn đưa bình nước về phía An.", "An nhắc chuyện cũ.", "An chưa đưa bình nước tới mẹ.",
])
def test_no_applicable_approach_is_not_a_pass(note):
    decisions = []
    assert not outline_cut_problem(RULE, [single(READY + " " + note)], decisions=decisions)
    assert not decisions


def passage():
    return source("Vy định chuyển kệ vào phòng cùng bạn.", "Đúng hai cảnh.",
                  "Cảnh một chỉ có Vy và dừng khi Vy đặt kệ xuống phía sân, hai tay còn giữ kệ.",
                  "Cảnh hai. Hai người đổi tay trước khi chuyển kệ qua rãnh.")


def pair(action):
    return [scene(action + " Vy đặt kệ xuống phía sân, hai tay còn giữ kệ.", "Vy"),
            SimpleNamespace(id="two", characters="Vy, Giang", action="Hai người đổi tay rồi chuyển kệ qua rãnh.")]


@pytest.mark.parametrize("action", [
    "Vy nhấc kệ gỗ vượt qua rãnh rồi kéo về.", "Cô đưa kệ qua rãnh.",
    "Vy đẩy kệ qua rãnh, nhưng vướng chân vào ghế.", "Vy đẩy kệ qua rãnh bên cửa.", "Vy vừa nhìn ra đường vừa nâng kệ qua rãnh.",
    "Vy gặp mép đá của rãnh ở sân. Vy nhấc bổng kệ qua mép đá sang phía sân.",
    "Vy nhấc kệ lên qua rãnh rồi kéo về.", "Vy chuyển kệ qua rãnh nhưng chưa buông tay.",
])
def test_crossing_a_boundary_assigned_to_the_next_scene_fails_even_if_final_side_matches(action):
    decisions = []
    assert outline_cut_problem(passage(), pair(action), target=1, decisions=decisions)
    assert decisions[0].verdict == "FAIL" and decisions[0].scene == 1
    assert decisions[0].evidence in action and decisions[0].requirement in passage().constraints[-1]
    assert not outline_cut_problem(passage(), pair(action), target=2)


@pytest.mark.parametrize("action", [
    "Vy muốn nhấc kệ qua rãnh.", "Vy nhấc kệ lên nhưng chưa qua rãnh.",
    "Vy nâng kệ về phía rãnh.", "Vy nhấc kệ vượt qua thanh gỗ.", "Vy nhấc túi qua rãnh.",
    "Vy chưa chuyển kệ qua rãnh.", "Vy định đưa kệ qua rãnh.", "Vy thử đẩy kệ qua rãnh nhưng bị kẹt.",
    "Vy kể chuyện đẩy kệ qua rãnh.", "Vy gọi bạn để chuyển kệ qua rãnh.", "Vy bước qua rãnh rồi nhấc kệ.",
    "Vy đẩy kệ qua rãnh nhưng chưa qua được.", "Vy định đẩy kệ qua rãnh nhưng không qua được.",
])
def test_obstacle_intention_unrelated_item_and_different_boundary_do_not_prove_crossing(action):
    assert not outline_cut_problem(passage(), pair(action), target=1)


def test_the_transition_cannot_do_the_next_scenes_work():
    scenes = pair("Vy xê kệ về phía rãnh.")
    assert outline_cut_problem(passage(), scenes, target=1, transitions={"one": "Vy đẩy kệ qua rãnh."})
    assert not outline_cut_problem(passage(), scenes, target=1, transitions={"one": "Vy nhìn qua rãnh."})


@pytest.mark.parametrize("rule", [
    "Hai người chuyển kệ qua cửa.", "Hai người đổi tay. Hai người chuyển kệ qua cửa.",
    "Hai người đổi tay trước khi chuyển kệ qua cửa vào phòng.",
    "Sau khi đổi tay, hai người chuyển kệ qua cửa.", "Hai người đổi tay rồi chuyển kệ qua cửa.",
])
def test_the_boundary_is_separate_from_the_destination(rule):
    ctx = passage()
    ctx.constraints[-1] = "Cảnh hai. " + rule
    assert outline_cut_problem(ctx, pair("Vy chuyển kệ qua cửa ra sân."), target=1)
    assert not outline_cut_problem(ctx, pair("Vy chuyển kệ qua cửa sổ."), target=1)
    ctx.constraints[-2] = "Cảnh một. Vy chuyển kệ qua cửa ra sân."
    assert not outline_cut_problem(ctx, pair("Vy chuyển kệ qua cửa ra sân."), target=1)


def test_writer_uses_action_blocks_only_and_preserves_the_saved_outline():
    frozen = Scene(id=str(uuid4()), title="Bên bàn", action=single(CARRY + " " + READY).action, characters="An, Bà Nhàn")
    script = SimpleNamespace(source_outline=SimpleNamespace(source=SimpleNamespace(context=RULE), scenes=[frozen]))
    target = SimpleNamespace(source_scene_id=frozen.id)
    lines = [SimpleNamespace(kind="action", text=CARRY), SimpleNamespace(kind="dialogue", text=READY),
             SimpleNamespace(kind="action", text=STOP)]
    replacement = SimpleNamespace(blocks=lines, heading="Bên bàn")
    assert not _scene_order_error(script, target)
    with pytest.raises(SequenceViolation) as err:
        _scene_order_error(script, target, replacement)
    assert err.value.decision.block_number == 1
    assert READY in frozen.action
    lines[1].kind = "action"
    assert not _scene_order_error(script, target, replacement)


@pytest.mark.parametrize("edit", ["erase", "no_cut", "after", "dialogue", "repeat", "swap",
                                  "tail", "wrong_end", "relift", "wrong_move", "reverse", "two_releases"])
def test_writer_may_not_remove_the_whole_approved_sequence_or_add_a_response(edit):
    frozen = Scene(id=str(uuid4()), title="Bàn", action=single(CARRY + " " + READY).action,
                   characters="An, Bà Nhàn")
    script = SimpleNamespace(source_outline=SimpleNamespace(source=SimpleNamespace(context=RULE), scenes=[frozen]))
    target = SimpleNamespace(source_scene_id=frozen.id)
    parts = {
        "erase": [STOP], "no_cut": [CARRY, READY], "after": [CARRY, READY, STOP, "An ngẩng đầu."],
        "dialogue": [CARRY, READY, STOP, "Con nhé!"], "repeat": [CARRY, READY, READY, STOP],
        "swap": [CARRY, READY, STOP.replace("An", "Bà Nhàn")],
        "tail": [CARRY, READY, STOP[:-1] + " rồi An quay đi."],
        "wrong_end": [CARRY, READY, STOP.replace("mẹ", "bố")],
        "relift": [CARRY, READY, "An lại nhấc bình nước lên.", STOP],
        "wrong_move": [CARRY.replace("mẹ", "bố"), READY, STOP],
        "reverse": ["An đưa bình nước tới mẹ sau khi đặt bình nước trước mẹ.", STOP],
        "two_releases": [CARRY, READY, STOP[:-1] + " rồi " + STOP],
    }[edit]
    blocks = [SimpleNamespace(kind="action", text=text) for text in parts]
    if edit == "dialogue":
        blocks[-1].kind = "dialogue"
    with pytest.raises(SequenceViolation):
        _scene_order_error(script, target, SimpleNamespace(blocks=blocks, heading="Bàn"))


def test_unknown_performer_needs_review_even_with_correct_terminal_position():
    notes = []
    action = single("Cô đưa bình nước về phía mẹ. " + READY)
    assert outline_cut_problem(RULE, [action], decisions=notes)
    assert notes[0].verdict == "UNCERTAIN" and notes[0].reason == "actor"
    assert not outline_cut_problem(RULE, [action], decisions=[], defer_uncertain=True)


@pytest.mark.parametrize("line,valid", [
    ("Thu nhấc túi vải đã buộc và đặt túi vải trước mặt Duyên.", True),
    ("Thu nhấc túi vải đã đóng và đặt túi vải trước mặt Duyên.", True),
    ("Thu nhấc túi vải đã chuẩn bị và đặt túi vải trước Duyên.", True),
    ("Thu nhấc túi vải đã buộc và đặt nó trước mặt Duyên.", True),
    ("Thu nhấc túi vải đã buộc và đặt túi vải đã buộc trước Duyên.", True),
    ("Thu nhấc túi vải đã buộc và đưa tới Duyên rồi đặt túi vải trước Duyên.", True),
    ("Thu nhấc túi vải đã đặt trước Duyên.", False),
    ("Thu nhấc túi vải đã buộc và Duyên đặt túi vải trước Duyên.", False),
    ("Thu nhấc túi vải đã buộc và đặt túi giấy trước Duyên.", False),
    ("Thu nhấc túi vải đã buộc và định đặt túi vải trước Duyên.", False),
    ("Thu nhấc túi vải đã buộc và đặt túi vải trước Phương.", False),
    ("Thu nhấc túi vải đã đóng và không đặt túi vải trước Duyên.", False),
    ("Thu nhấc túi vải đã buộc và đặt nó trước Duyên rồi nhấc nó lên.", False),
])
def test_a_qualified_item_retains_the_lifters_identity_before_release(line, valid):
    end = "Thu buông tay khỏi túi vải đã đặt trước Duyên."
    lead = "Thu đưa túi vải về phía Duyên."
    ctx = source("Thu soạn hàng.", "Dừng khi " + end)
    frozen = Scene(id=str(uuid4()), title="Tiệm", characters="Thu, Duyên",
                   action=f"{lead} Thu đặt túi vải trước Duyên. {end}")
    script = SimpleNamespace(source_outline=SimpleNamespace(source=SimpleNamespace(context=ctx), scenes=[frozen]))
    target = SimpleNamespace(source_scene_id=frozen.id)
    parts = [lead, line, end]
    assert (not outline_cut_problem(ctx, [scene(" ".join(parts), frozen.characters)])) == valid
    edit = SimpleNamespace(blocks=[SimpleNamespace(kind="action", text=t) for t in parts], heading="Tiệm")
    if valid:
        assert not _scene_order_error(script, target, edit)
    else:
        with pytest.raises(SequenceViolation):
            _scene_order_error(script, target, edit)


def test_short_and_full_release_need_same_unique_author_item_in_this_scene():
    from app.application.outline_cuts import scene_action_cuts

    short = STOP.replace("bình nước đã đặt trước", "bình vừa đặt trước mặt").rstrip(".")
    full = STOP.rstrip(".")
    ctx = source("Cắt khi " + short + ".", "Dừng khi " + STOP)
    placed = single("An nhấc bình nước đã rót và đặt bình nước trước mẹ.")
    assert not outline_cut_problem(ctx, [placed])
    assert outline_cut_problem(ctx, [single(CARRY)])
    assert outline_cut_problem(ctx, [scene(placed.action.replace("bình nước", "bình sữa"), placed.characters)])
    assert scene_action_cuts({"1": [short], "final": [full]}, 1, 2) == [short]
    for other in (full.replace("mẹ", "bố"), full.replace("An", "Lan")):
        assert scene_action_cuts({"1": [short, other]}, 1, 1) == [short, other]
    ambiguous = [short, full, full.replace("nước", "sữa")]
    assert scene_action_cuts({"final": ambiguous}, 1, 1) == ambiguous


@pytest.mark.parametrize("lead", ["An nhìn bà Nhàn", "An chờ bà Nhàn", "An mỉm cười trong lúc bà Nhàn"])
def test_release_cannot_be_assigned_to_an_onlooker(lead):
    assert outline_cut_problem(RULE, [scene(f"{CARRY} {READY} {lead} {STOP[3:]}", "An, Bà Nhàn")])


SLIDE = source("An đưa bình nước về phía mẹ.", "Dừng khi " + STOP)


@pytest.mark.parametrize("verb", ["đẩy", "kéo"])
@pytest.mark.parametrize("then, valid", [
    ("", False), ("An hạ bình nước xuống trước mẹ.", True),
    ("An định đặt bình nước trước mẹ.", False), ("Bà Nhàn đặt bình nước trước mẹ.", False),
    ("An hạ bình sữa xuống trước mẹ.", False), ("An đặt bình nước trước bố.", False),
])
def test_sliding_towards_the_recipient_is_not_arrival(verb, then, valid):
    path = f"An {verb} bình nước về phía mẹ."
    assert (not outline_cut_problem(SLIDE, [single(f"{path} {then}".strip())])) == valid


@pytest.mark.parametrize("then, valid", [
    ("An đẩy bình nước tới trước mặt mẹ.", True),
    ("An đang đẩy bình nước tới trước mặt mẹ.", False),
    ("An kéo bình nước đến trước mẹ.", True),
    ("An kéo bình nước đến trước bố.", False),
    ("An kéo bình nước về phía trước mặt mẹ.", False),
])
def test_sliding_to_the_mark_needs_the_exact_endpoint(then, valid):
    assert (not outline_cut_problem(SLIDE, [single(then)])) == valid


@pytest.mark.parametrize("instruction, needs_placement", [
    ("An định đưa bình nước về phía mẹ.", False),
    ("An chia nước vào hai bình và đưa một phần về phía mẹ.", True),
    ("An chia sữa vào hai bình và đưa một phần về phía mẹ.", False),
    ("An đưa bình sữa về phía mẹ.", False),
    ("An đưa bình nước về phía bố.", False),
    ("An cầm bình nước.", False),
])
def test_source_scope_of_the_extra_slide_check(instruction, needs_placement):
    context = source(instruction, "Dừng khi " + STOP)
    assert bool(outline_cut_problem(context, [single("An đẩy bình nước về phía mẹ.")])) is needs_placement


@pytest.mark.parametrize("instruction, applies", [
    ("Cảnh một. An đưa bình nước về phía mẹ.", True),
    ("Cảnh hai. An đưa bình nước về phía mẹ.", False),
    ("Cảnh hai, An mở cửa. An đưa bình nước về phía mẹ.", False),
    ("Cảnh một. An có thể đưa bình nước về phía mẹ.", False),
    ("Ví dụ, An đưa bình nước về phía mẹ.", False),
    ("An đưa bình nước về phía mẹ?", False),
    ("An nói “An đưa bình nước về phía mẹ.”", False),
    ("Bà Nhàn chia nước vào hai bình và An đưa một phần về phía mẹ.", False),
])
def test_transfer_requires_evidence_in_the_right_scene(instruction, applies):
    ctx = source(instruction, "Dừng khi " + STOP)
    assert bool(outline_cut_problem(ctx, [single("An đẩy bình nước về phía mẹ.")], target=1)) is applies


@pytest.mark.parametrize("line, valid", [
    ("An đẩy bình nước về phía mẹ.", False),
    ("An kéo bình nước đến trước mặt mẹ.", True),
    ("An kéo bình nước về phía mẹ. An đặt bình nước trước mẹ.", True),
])
def test_writer_slide_evidence_comes_from_action_blocks(line, valid):
    frozen = Scene(id=str(uuid4()), title="Bàn", action=single(CARRY + " " + READY).action,
                   characters="An, Bà Nhàn")
    script = SimpleNamespace(source_outline=SimpleNamespace(source=SimpleNamespace(context=SLIDE), scenes=[frozen]))
    target = SimpleNamespace(source_scene_id=frozen.id)
    blocks = [SimpleNamespace(kind="action", text=line), SimpleNamespace(kind="dialogue", text=READY),
              SimpleNamespace(kind="action", text=STOP)]
    edit = SimpleNamespace(blocks=blocks, heading="Bàn")
    if valid:
        assert not _scene_order_error(script, target, edit)
    else:
        with pytest.raises(SequenceViolation):
            _scene_order_error(script, target, edit)


@pytest.mark.parametrize("first, duplicate", [
    ("Bình nhấc khay trên bàn.", "Bình nhấc khay khỏi bàn."),
    ("Bình nhấc khay khỏi bàn.", "Bình cầm quai khay rồi nhấc nó khỏi bàn."),
    ("Bình nhấc khay.", "Bình nhấc lại khay lên."),
])
def test_repair_quotes_the_repeated_lift_instead_of_the_valid_cut(first, duplicate):
    cut = "Bình đặt khay cạnh ghế."
    ctx = source("Bình soạn đồ.", f"Cảnh một chỉ có Bình và dừng khi {cut}")
    row = scene(f"{first} Bình nhìn ra cửa. {duplicate} {cut}", "Bình")
    problem = outline_cut_problem(ctx, [row])
    assert problem
    items, message = repair_items(ctx, row, {}, problem)
    assert [(v["code"], v["evidence"]) for v in items] == [("repeated_action", duplicate)]
    assert "nhấc" in message and message.count("Giữ một lần nhấc") == 1


def repair_items(ctx, row, rules, problem):
    from app.application.outline_cuts import cut_instructions
    from app.application.outline_repair import targets

    selected, message = targets(ctx, [row], {row.id: ""}, rules, cut_instructions(ctx),
                                [SimpleNamespace(verdict="FAIL")], problem)
    return selected[0]["violations"], message


@pytest.mark.parametrize("instruction, quantity", [
    ("An dùng hai bình có sẵn.", True),
    ("An dùng ba bình có sẵn.", False),
    ("An dùng hai hộp có sẵn.", False),
])
def test_missing_placement_does_not_hide_an_independent_quantity_violation(instruction, quantity):
    split = "An rót nước từ một bình sang hai bình."
    slide = "An đẩy bình nước về phía mẹ."
    row = single(f"{split} {slide}")
    problem = outline_cut_problem(SLIDE, [row])
    assert problem and "đặt" in problem
    items, message = repair_items(SLIDE, row, {"1": [instruction], "2": ["An dùng hai bình có sẵn."]}, problem)
    assert any(v["code"] == "missing_action" and v["evidence"] == slide for v in items)
    extras = [v for v in items if v["code"] == "quantity"]
    assert extras == ([dict(code="quantity", field="action", requirement=instruction, evidence=split)]
                      if quantity else [])
    assert ("bình nguồn" in message) is quantity

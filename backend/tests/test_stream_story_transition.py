"""A missing provider turn is recoverable only from an explicit change in the author's text."""
import json
import unicodedata
from types import SimpleNamespace
from uuid import uuid4

import pytest

from app.api.schemas.projects import AuthorContext
from app.application.ai_provider import ProviderUnavailableError
from app.application.outline_cuts import authored_plan_sections
from app.application.story_turns import PENDING, story_sections
from test_draft_runs import drafting  # noqa: F401
from test_family_story_turns import parts
from test_performed_action_order import Section
from test_projects import payload, project_client, start_project  # noqa: F401

START = ("Mẹ muốn ăn vải đầu mùa. Trên đường về, Huy đạp xe, hai túi vải treo hai bên tay lái. "
         "Một túi trượt ra ngoài, ghi đông lệch hẳn sang trái. Huy bóp phanh, chống chân xuống đất.")
CHOICE = "Thay vì đạp tiếp, Huy xuống xe, kéo hai quai túi sát vào giữa ghi đông."
BASE = CHOICE.replace("xe, kéo", "xe và kéo")
TURN = "Huy dắt xe đi bộ, bánh trước lăn thẳng, hai túi nằm yên."
ENTRY = "Vào bếp, Huy đặt hai túi lên bàn rồi xoa vết hằn đỏ trên tay."
CUE = "Mẹ thấy vết hằn, kéo ghế bên cạnh mình và nói “Ngồi xuống ăn với mẹ đi.”"
IDEA = " ".join([START, CHOICE, TURN, ENTRY, CUE])
RULE = ("Phim ngắn 120 giây, đúng hai cảnh, chỉ có Huy và mẹ. Cảnh một trên đường về, giữ trọn chuyển biến "
        "từ đạp xe sang dắt xe và kết quả bánh xe lăn thẳng. Cảnh hai trong bếp, Huy đặt vải lên bàn trước "
        "khi mẹ kéo ghế. Câu thoại duy nhất do mẹ nói nguyên văn “Ngồi xuống ăn với mẹ đi.” Cắt ngay sau "
        "câu này, trước khi Huy đáp. Không thuyết minh.")


def assemble(turn=None, *, idea=IDEA, rule=RULE, start=START, base=BASE, extra=(), fixed=None, full=False,
             resolution=CUE, image=None):
    ctx = AuthorContext(idea=idea, constraints=[rule, *extra], clarifications=[], pending_questions=[])
    plan = SimpleNamespace(middle=SimpleNamespace(escalation=base, turning_point=turn),
                           ending=SimpleNamespace(resolution=resolution, final_image=image))
    sections = [Section("Beginning", start), Section("Middle"),
                Section("Ending", resolution + " " + image if image else resolution), Section("Production Notes")]
    result = story_sections(sections, plan, ctx, authored_plan_sections(ctx) if fixed is None else fixed,
                            SimpleNamespace(target=120))
    if full:
        return tuple(section.content for section in result[:3])
    return result[1].content, result[2].content


@pytest.mark.parametrize("turn", [None, "", BASE])
def test_explicit_change_fills_only_the_missing_or_repeated_turn(turn):
    middle, ending = assemble(turn)
    assert middle == BASE + " " + TURN
    assert ending == ENTRY + " " + CUE


def test_planner_can_omit_the_lead_in_without_losing_the_authored_choice():
    base = CHOICE.split(", ", 1)[1]
    assert assemble(base=base)[0] == base + " " + TURN


def test_same_structure_different_person_action_and_result():
    start, choice, turn = "An chạy bộ.", "An dừng lại, chỉnh dây giày.", "An đi chậm, nhịp thở đều lại."
    rule = "Cảnh một trên đồi, giữ chuyển biến từ chạy bộ sang đi chậm và kết quả nhịp thở đều lại."
    idea = f"{start} {choice} {turn}"
    middle, _ = assemble(idea=idea, rule=rule, start=start, base=choice)
    assert middle == choice + " " + turn


@pytest.mark.parametrize("change", [
    "", TURN.replace("Huy", "Nam"), TURN.replace("dắt", "chưa dắt"),
    TURN.replace("dắt", "định dắt"), "Nếu " + TURN, f'“{TURN}”',
    TURN.replace("lăn thẳng", "lệch phải"), "Huy dắt xe đi bộ.", TURN + " " + TURN,
    TURN.replace("bánh trước", "bánh trước không"), "Cảnh hai. " + TURN,
])
def test_no_guessing_the_actor_outcome_or_scope(change):
    assert PENDING in assemble(idea=IDEA.replace(TURN, change))[0]


@pytest.mark.parametrize("options", [
    dict(rule=RULE.replace("giữ trọn", "có thể giữ trọn")),
    dict(rule=RULE.replace("giữ trọn", "không giữ trọn")),
    dict(rule=RULE.replace("Cảnh một", "Cảnh hai")),
    dict(rule=RULE.replace("đạp xe sang", "chạy bộ sang")),
    dict(rule=RULE.replace("lăn thẳng", "đứng yên")),
    dict(idea=IDEA.replace(CHOICE + " " + TURN, TURN + " " + CHOICE)),
    dict(start="Mai đạp xe về nhà."), dict(base="Huy dừng xe rồi mở túi."),
    dict(extra=["Không cho Huy dắt xe."]), dict(extra=["Huy không được dắt xe."]),
    dict(extra=["Cảnh một kết khi Huy xuống xe."]),
    dict(extra=["Cảnh một cắt ngay sau khi Huy xuống xe."]),
    dict(extra=["Cảnh một. Chỉ Nam dắt xe, Huy đứng lại."]),
    dict(extra=["Không được để bánh trước lăn thẳng."]),
    dict(idea=IDEA.replace(TURN, ", " + TURN)),
    dict(idea=IDEA.replace(CHOICE, "Cắt ngay sau khi Huy bóp phanh. " + CHOICE)),
    dict(idea=IDEA.replace(CHOICE, "Không đổi cách đi. " + CHOICE)),
    dict(idea=IDEA.replace("hai túi nằm yên", "mẹ kéo ghế")),
    dict(idea=IDEA.replace("hai túi nằm yên", "Huy đạp xe trở lại")),
    dict(idea=IDEA.replace("đi bộ, bánh", "rồi quay về, bánh")),
    dict(extra=["Cảnh hai Nam dắt xe thay Huy."]),
    dict(extra=["Cảnh một trên đường về, giữ chuyển biến từ đạp xe sang đi bộ và kết quả xe dừng lại."]),
    dict(start="Nếu Huy đạp xe, mẹ đi bộ."),
    dict(idea=IDEA.replace(CHOICE, "An kéo tay Huy."), base="An kéo tay Huy."),
    dict(idea=IDEA.replace("lăn thẳng, hai", "lăn thẳng, rồi Huy cãi nhau, hai")),
    dict(idea=IDEA.replace(TURN, TURN.replace("dắt xe", "dắt xeđạp"))),
    dict(fixed={"Beginning": START, "Middle": BASE, "Ending": CUE}),
])
def test_unconfirmed_conflicting_and_locked_turns_still_wait(options):
    assert PENDING in assemble(**options)[0]


@pytest.mark.parametrize("turn", [CUE, "Huy chạy ra ngõ.", "Cắt khi Huy xuống xe."])
def test_invalid_provider_turn_still_needs_review(turn):
    assert PENDING in assemble(turn)[0]


@pytest.mark.parametrize("entry", [
    ENTRY.replace("Huy", "An"), ENTRY.replace("bếp", "phòng khách"),
    ENTRY.replace("đặt hai túi lên bàn", "đặt hai túi xuống đất"),
    ENTRY.replace("rồi xoa vết hằn đỏ trên tay", "rồi mẹ kéo ghế"),
    ENTRY.replace("đặt hai túi", "đặt bát"), ENTRY.replace("đặt", "không đặt"),
])
def test_a_mismatched_scene_entry_cannot_be_attached_to_the_final_line(entry):
    assert assemble(idea=IDEA.replace(ENTRY, entry))[1] == CUE


def test_prior_reference_to_the_same_placement_is_not_replayed():
    assert assemble(start=START + " " + ENTRY)[1] == CUE


def test_does_not_replace_a_distinct_valid_proposal():
    proposal = "Huy dắt xe, bánh trước lăn thẳng."
    assert assemble(proposal)[0] == BASE + " " + proposal


INSTRUCTION = RULE.split(". ")[1] + "."
BRAKE = "Huy bóp phanh, chống chân xuống đất"
COMBINED = (BRAKE + ", sau đó xuống xe và kéo hai quai túi sát vào giữa ghi đông để khắc phục độ lệch.")
BEFORE_BRAKE = START.removesuffix(" " + BRAKE + ".")


@pytest.mark.parametrize("start,base,expected_start,expected_base", [
    (INSTRUCTION, BASE, START, BASE),
    (INSTRUCTION, COMBINED, START, CHOICE),
    (START, COMBINED, START, CHOICE),
    (BEFORE_BRAKE, COMBINED, BEFORE_BRAKE, COMBINED),
    (INSTRUCTION, COMBINED.replace(", sau đó", " rồi").split(" để")[0] + ".", START, CHOICE),
])
@pytest.mark.parametrize("repeat", [False, True])
def test_instruction_is_not_an_event_and_setup_is_only_performed_once(start, base, expected_start,
                                                                      expected_base, repeat):
    sections = assemble(base if repeat else None, start=start, base=base, full=True)
    assert sections == (expected_start, expected_base + " " + TURN, ENTRY + " " + CUE)
    assert " ".join(sections).count(BRAKE) == 1


def test_merged_actions_with_a_different_actor_and_prop():
    start = "An chạy bộ. An dừng lại."
    choice = "An buộc dây giày, chỉnh quai ba lô."
    turn = "An đi bộ, nhịp thở đều lại."
    rule = "Cảnh một, giữ chuyển biến từ chạy bộ sang đi bộ và kết quả nhịp thở đều lại."
    combined = "An dừng lại, sau đó buộc dây giày và chỉnh quai ba lô."
    assert assemble(idea=f"{start} {choice} {turn}", rule=rule, start=rule,
                    base=combined, full=True)[:2] == (start, choice + " " + turn)


@pytest.mark.parametrize("changes", [
    dict(idea=IDEA.replace("Trên đường về", "Trong phòng khách")),
    dict(idea=IDEA.replace("Huy bóp", "Huy định bóp"), base=BASE),
    dict(idea=IDEA.replace(CHOICE, CHOICE + " " + CHOICE), base=BASE),
    dict(idea=IDEA.replace("Huy bóp", "Mẹ kéo ghế. Huy bóp")),
    dict(idea=IDEA.replace("Huy bóp", "Huy bóp phanh, chống chân xuống đất. Huy bóp")),
    dict(idea=IDEA.replace("kéo hai quai", "Nam kéo hai quai"), base=COMBINED.replace("kéo", "Nam kéo")),
    dict(idea=IDEA.replace("Huy bóp", "Huy nhờ Nam bóp"), base=COMBINED.replace("Huy bóp", "Huy nhờ Nam bóp")),
    dict(start=START.replace("Huy bóp", "Nam bóp")),
    dict(start=START.replace("Huy bóp", "Nam đợi Huy bóp")),
    dict(start=START + " Cắt ngay sau khi Huy xuống xe."),
    dict(extra=["Huy không kéo quai túi."]),
    dict(extra=["Cảnh một. Huy chưa quyết định xuống xe."]),
    dict(base=COMBINED.replace("độ lệch", "sự cố")),
    dict(idea=IDEA.replace("Mẹ muốn ăn vải đầu mùa.", "Mẹ nói “Đi đi.”")),
    dict(idea=IDEA.replace("Huy bóp", BASE + " Huy bóp")),
    dict(idea=IDEA.replace("kéo hai quai", "Nam kéo hai quai"), base=BASE.replace("kéo", "Nam kéo")),
    dict(idea=IDEA.replace("Huy bóp", "Mẹ kéo ghế bên cạnh mình. Huy bóp")),
    dict(idea=IDEA.replace("Huy bóp", "Huy đặt hai túi lên bàn. Huy bóp")),
    dict(idea=IDEA.replace("Huy bóp", "Huy dắt xe. Huy bóp")),
    dict(idea=IDEA.replace(ENTRY, "")),
    dict(idea=IDEA.replace(ENTRY, ENTRY + " " + ENTRY)),
    dict(idea=IDEA.replace(ENTRY + " " + CUE, CUE + " " + ENTRY)),
    dict(idea=IDEA.replace("Huy đặt", "Nam đặt")),
    dict(idea=IDEA.replace("Huy đặt", "Huy chưa đặt")),
    dict(idea=IDEA.replace("hai túi lên bàn", "hai túi lên ghế")),
    dict(idea=IDEA + " Huy đáp."),
    dict(extra=["Cảnh hai. Không xoa vết hằn đỏ trên tay."]),
    dict(start=INSTRUCTION.replace("một", "hai")),
    dict(start=INSTRUCTION + " Huy dắt xe đến chợ."),
    dict(start="Nam đạp xe. " + INSTRUCTION),
    dict(start=INSTRUCTION.replace("giữ trọn", "không giữ trọn")),
    dict(start="Huy chưa đạp xe."), dict(start="Huy đã dắt xe."),
    dict(idea=IDEA.replace("Huy đạp xe", "Nam đạp xe")),
    dict(idea=IDEA.replace("Huy đạp xe", "Huy định đạp xe")),
    dict(idea=IDEA.replace("Huy bóp", "Nam bóp")),
    dict(idea=IDEA.replace("Huy bóp", "Huy không bóp")),
    dict(idea=IDEA.replace(CHOICE, "Mẹ gọi Huy. " + CHOICE)),
    dict(idea=IDEA.replace("Huy xuống", "Nam xuống")),
    dict(idea=IDEA.replace("Huy dắt", "Huy có thể dắt")),
    dict(base=COMBINED.replace("Huy", "Nam")),
    dict(base=COMBINED.replace("xuống xe", "Nam xuống xe")),
    dict(base=COMBINED.replace("xuống xe", "chưa xuống xe")),
    dict(base=COMBINED.replace("kéo", "định kéo")),
    dict(base=COMBINED.replace("hai quai túi", "một quai túi")),
    dict(base=COMBINED.replace("sát vào giữa", "ra ngoài")),
    dict(base=COMBINED.replace("bóp phanh, chống chân xuống đất", "chống chân xuống đất, bóp phanh")),
    dict(base=COMBINED.replace("để khắc phục độ lệch", "rồi quay về")),
    dict(base=COMBINED.replace("để khắc phục độ lệch", "để mẹ kéo ghế")),
    dict(base=COMBINED.replace("độ lệch", "độ lệch rồi Huy đáp")),
    dict(extra=["Cảnh một cắt ngay sau khi Huy xuống xe."]),
    dict(extra=["Không được để Huy dắt xe."]),
    dict(fixed={"Beginning": INSTRUCTION, "Middle": COMBINED, "Ending": CUE}),
])
def test_preserve_review_for_unconfirmed_merge(changes):
    options = dict(start=INSTRUCTION, base=COMBINED) | changes
    beginning, middle, ending = assemble(full=True, **options)
    assert PENDING in middle and TURN not in middle
    assert beginning == options["start"] and ending == CUE


@pytest.mark.parametrize("start,base", [(START, BASE), (INSTRUCTION, COMBINED)])
def test_decomposed_vietnamese_source_keeps_the_same_choice(start, base):
    middle, ending = assemble(idea=unicodedata.normalize("NFD", IDEA), start=start, base=base)
    assert unicodedata.normalize("NFC", middle) == (BASE if base == BASE else CHOICE) + " " + TURN
    assert unicodedata.normalize("NFC", ending) == ENTRY + " " + CUE


def test_distinct_proposal_keeps_its_original_sections():
    proposal = "Huy dắt xe, bánh trước lăn thẳng."
    assert assemble(proposal, start=INSTRUCTION, base=COMBINED, full=True) == (
        INSTRUCTION, COMBINED + " " + proposal, CUE)


# Reconstruct the visible sections, not an assumed raw provider response.
ROAD = ("Huy đạp xe trên đường về nhà, mang theo hai túi vải đầu mùa treo ở hai bên tay lái. "
        "Một túi trượt ra ngoài, làm ghi đông lệch hẳn sang trái, buộc Huy phải bóp phanh và chống chân xuống đất.")
DELIVERY = ("Huy đạp xe trên đường về nhà với hai túi vải treo hai bên tay lái để mang quà đầu mùa cho mẹ. "
            "Một túi trượt ra ngoài làm ghi đông lệch hẳn sang trái, buộc Huy phải bóp phanh và chống chân xuống đất.")
BALANCE = "Thay vì đạp tiếp, Huy xuống xe và kéo hai quai túi sát vào giữa ghi đông để cân bằng."
ADJUST = CHOICE[:-1] + " để cân bằng lại."
JOINED = ("Huy dắt xe đi bộ với bánh trước lăn thẳng, hai túi nằm yên, rồi vào bếp đặt vải lên bàn "
          "và xoa vết hằn đỏ trên tay.")


def ending_turn(**changes):
    options = dict(start=ROAD, base=ADJUST, resolution=JOINED, image=CUE, full=True) | changes
    return assemble(**options)


@pytest.mark.parametrize("resolution", [
    JOINED, JOINED.replace(" với bánh", ", bánh"), JOINED.replace("đặt vải", "đặt hai túi"),
    TURN + " " + ENTRY,
])
@pytest.mark.parametrize("repeat", [False, True])
def test_move_only_the_confirmed_response_out_of_the_ending(resolution, repeat):
    sections = ending_turn(resolution=resolution, turn=ADJUST if repeat else None)
    assert sections == (ROAD, ADJUST + " " + TURN, ENTRY + " " + CUE)
    for action in ["dắt xe", "lăn thẳng", "đặt hai túi", "xoa vết hằn", "kéo ghế", "Ngồi xuống"]:
        assert " ".join(sections).count(action) == 1


def test_move_uses_author_words_with_another_actor_item_and_room():
    def change(text):
        return (text.replace("Huy", "An").replace("hai túi", "hai giỏ")
                .replace("vải", "cam").replace("bếp", "sân").replace("bàn", "kệ"))

    sections = ending_turn(idea=change(IDEA), rule=change(RULE), start=change(ROAD),
                           base=change(CHOICE), resolution=change(JOINED))
    assert sections == (change(ROAD), change(CHOICE + " " + TURN), change(ENTRY) + " " + CUE)


def test_split_preserves_decomposed_source_text():
    source = unicodedata.normalize("NFD", IDEA)
    _, middle, ending = ending_turn(idea=source)
    assert middle == ADJUST + " " + unicodedata.normalize("NFD", TURN)
    assert unicodedata.normalize("NFC", ending) == ENTRY + " " + CUE


@pytest.mark.parametrize("resolution", [
    JOINED.replace("Huy", "Nam"), JOINED.replace("dắt xe", "chưa dắt xe"),
    JOINED.replace("dắt xe", "định dắt xe"), "Nếu " + JOINED,
    JOINED.replace("bánh trước", "bánh sau"), JOINED.replace("lăn thẳng", "lệch phải"),
    JOINED.replace("hai túi nằm yên", "hai túi rơi xuống"), TURN + " " + JOINED,
    JOINED.replace("rồi vào", "rồi Nam vào"), JOINED.replace("vào bếp", "qua sân"),
    JOINED.replace("đặt vải", "đặt sách"), JOINED.replace("lên bàn", "xuống đất"),
    JOINED.replace("đặt vải", "mẹ kéo ghế rồi đặt vải"), JOINED.replace("và xoa", "và mẹ xoa"),
    JOINED.replace("và xoa vết hằn đỏ trên tay", ""), JOINED[:-1] + " rồi Huy đáp.",
    ENTRY + " " + TURN, JOINED.replace("rồi vào", "cắt ngay rồi vào"),
    JOINED.replace("rồi vào", "trước khi vào"), JOINED.replace("rồi vào", "rồi mở cửa và vào"),
])
def test_do_not_delete_conflicting_or_unaccounted_actions(resolution):
    beginning, middle, ending = ending_turn(resolution=resolution)
    assert PENDING in middle and TURN not in middle
    assert beginning == ROAD
    assert ending.endswith(CUE)


@pytest.mark.parametrize("changes", [
    dict(start=ROAD.replace("Huy đạp", "Nam đạp")),
    dict(start=ROAD + " " + TURN),
    dict(start=ROAD + " " + CHOICE),
    dict(start=ROAD + " Mẹ kéo ghế."),
    dict(start=ROAD + " Huy không xuống xe."),
    dict(start=ROAD + " Cắt khi Huy xuống xe."),
    dict(start=ROAD + " Huy vào bếp."),
    dict(start=ROAD + " Huy vào bếp đặt vải lên bàn."),
    dict(start=ROAD + " Bánh trước lăn thẳng."),
    dict(start=ROAD.replace("trên đường về nhà", "trong bếp")),
    dict(rule=RULE.split(" Câu thoại")[0]),
    dict(rule=RULE.replace("Cắt ngay sau câu này, trước khi Huy đáp.", "Huy đáp sau câu này.")),
    dict(idea=IDEA.replace("kéo ghế", "kéo ghế rồi kéo ghế"),
         image=CUE.replace("kéo ghế", "kéo ghế rồi kéo ghế")),
    dict(idea=IDEA.replace("rồi xoa", "rồi Nam xoa"), resolution=JOINED.replace("và xoa", "và Nam xoa")),
    dict(idea=IDEA.replace("rồi xoa", "rồi mẹ xoa"), resolution=JOINED.replace("và xoa", "và mẹ xoa")),
    dict(base=ADJUST.replace("Huy", "Nam")), dict(base=ADJUST.replace("hai quai", "một quai")),
    dict(base=ADJUST.replace("cân bằng lại", "mẹ kéo ghế")),
    dict(idea=IDEA.replace(TURN, "")), dict(idea=IDEA.replace(TURN, TURN + " " + TURN)),
    dict(idea=IDEA.replace(ENTRY, "")), dict(idea=IDEA.replace("Huy đặt", "Nam đặt")),
    dict(idea=IDEA.replace(ENTRY + " " + CUE, CUE + " " + ENTRY)),
    dict(idea=IDEA.replace("hai túi vải", "hai túi sách")),
    dict(idea=IDEA + " Huy đáp."),
    dict(rule=RULE.replace("Cảnh một", "Cảnh hai")),
    dict(rule=RULE.replace("trong bếp", "trong phòng")),
    dict(rule=RULE.replace("trước khi", "sau khi")),
    dict(rule=RULE.replace("đặt vải", "đặt sách")),
    dict(extra=["Cảnh một cắt ngay sau khi Huy xuống xe."]),
    dict(extra=["Huy không được dắt xe."]),
    dict(fixed={"Beginning": ROAD, "Middle": ADJUST, "Ending": JOINED + " " + CUE}),
    dict(image=CUE + " Huy đáp."), dict(image=CUE.replace("Mẹ thấy", "Nam thấy")),
])
def test_ambiguous_source_or_changed_cut_still_needs_review(changes):
    start, middle, end = ending_turn(**changes)
    assert PENDING in middle and TURN not in middle
    assert start == changes.get("start", ROAD)
    assert "dắt xe" in end


@pytest.mark.parametrize("act", ["không kéo ghế", "định kéo ghế", "Nam kéo ghế", "ba kéo ghế"])
def test_a_repeated_but_inconsistent_closing_action_is_not_evidence(act):
    cue = CUE.replace("kéo ghế", act)
    _, middle, ending = ending_turn(idea=IDEA.replace(CUE, cue), image=cue)
    assert PENDING in middle and TURN not in middle
    assert ending == JOINED + " " + cue


def test_replacing_a_conflicting_quote_must_not_authorize_the_missing_turn():
    _, middle, ending = ending_turn(image="Nam nói “Được rồi.”", base=CHOICE)
    assert PENDING in middle and TURN not in middle and ending == CUE


def test_splitting_never_restores_an_action_filtered_by_the_author():
    _, middle, ending = ending_turn(extra=["Không xoa vết hằn đỏ trên tay."])
    assert PENDING in middle and TURN not in middle and ending == CUE


def test_splitting_does_not_override_a_distinct_proposal():
    proposal = "Huy nhìn xuống tay lái."
    assert ending_turn(turn=proposal) == (ROAD, ADJUST + " " + proposal, JOINED + " " + CUE)


RIDE = ("Huy đạp xe trên đường về, hai túi vải treo hai bên tay lái. Một túi trượt ra ngoài, "
        "ghi đông lệch hẳn sang trái, buộc Huy phải bóp phanh và chống chân xuống đất.")
SHIFT = "Huy xuống xe, kéo hai quai túi sát vào giữa ghi đông và chuyển sang dắt xe đi bộ."
OPENING = RIDE + " " + SHIFT
OBSERVED = "Huy dắt xe đi bộ trên đường về nhà, quan sát bánh trước lăn thẳng và hai túi nằm yên."


def opening_turn(**changes):
    return assemble(**(dict(start=OPENING, base=OBSERVED, full=True) | changes))


@pytest.mark.parametrize("body", [OBSERVED, TURN])
@pytest.mark.parametrize("repeat", [False, True])
def test_move_choice_only_and_retain_the_complete_observation(body, repeat):
    sections = opening_turn(base=body, turn=body if repeat else None)
    assert sections == (RIDE, CHOICE + " " + body, ENTRY + " " + CUE)
    for action in ["xuống xe", "dắt xe", "lăn thẳng", "đặt hai túi", "xoa vết hằn", "kéo ghế", "Ngồi xuống"]:
        assert " ".join(sections).count(action) == 1


def test_keep_source_spelling_and_existing_placement():
    source = unicodedata.normalize("NFD", IDEA)
    sections = opening_turn(idea=source, start=START + " " + SHIFT, resolution=ENTRY, image=CUE)
    assert sections[1] == unicodedata.normalize("NFD", CHOICE) + " " + OBSERVED
    assert tuple(unicodedata.normalize("NFC", s) for s in sections) == (START, CHOICE + " " + OBSERVED, ENTRY + " " + CUE)


def test_split_opening_uses_the_source_actor_and_items():
    def change(text):
        return (text.replace("Huy", "An").replace("túi", "giỏ")
                .replace("vải", "cam").replace("bếp", "sân").replace("bàn", "kệ"))

    sections = opening_turn(idea=change(IDEA), rule=change(RULE), start=change(OPENING), base=change(OBSERVED))
    assert sections == (change(RIDE), change(CHOICE + " " + OBSERVED), change(ENTRY) + " " + CUE)


@pytest.mark.parametrize("options", [
    dict(extra=["Cảnh một, chỉ Nam được xuống xe."]), dict(extra=["Cảnh một Huy kéo một quai túi."]),
    dict(extra=["Cảnh hai xảy ra ở sân."]), dict(extra=["Cảnh hai. Huy xoa tay sau khi mẹ mời."]),
    dict(extra=["Chỉ Nam được xuống xe."]), dict(extra=["Cảnh ba mẹ mời Huy."]),
    dict(idea=IDEA.replace("Huy bóp", "Huy xuống xe. Huy bóp"),
         start=START.replace("Huy bóp", "Huy xuống xe. Huy bóp") + " " + SHIFT),
    dict(idea=IDEA.replace("Huy bóp", "Huy kéo hai quai túi sát vào giữa ghi đông. Huy bóp"),
         start=START.replace("Huy bóp", "Huy kéo hai quai túi sát vào giữa ghi đông. Huy bóp") + " " + SHIFT),
    dict(start=RIDE), dict(start="Cảnh một. " + OPENING), dict(start=OPENING + " " + SHIFT),
    dict(start=OPENING.replace("Huy xuống", "Nam xuống")), dict(start=OPENING.replace("hai quai", "một quai")),
    dict(start=OPENING.replace("đường về", "sân nhà")), dict(start=OPENING.replace("Huy đạp", "Nam đạp")),
    dict(start=OPENING.replace("và chuyển", "rồi nhìn mẹ và chuyển")),
    dict(start=OPENING.replace("và chuyển", "và Nam chuyển")), dict(start=OPENING.replace("xuống", "chưa xuống")),
    dict(start=OPENING.replace("dắt xe", "dắt xe chậm rồi")),
    dict(base=OBSERVED.replace("Huy", "Nam")), dict(base=OBSERVED.replace("bánh trước", "bánh sau")),
    dict(base=OBSERVED.replace("lăn thẳng", "lăn lệch")), dict(base=OBSERVED.replace("hai túi", "một túi")),
    dict(base=OBSERVED.replace("quan sát", "không thấy")), dict(base=OBSERVED.replace("trên đường về nhà", "ở sân")),
    dict(base=OBSERVED.split(",")[0] + "."), dict(base=OBSERVED + " " + TURN),
    dict(base=OBSERVED + " Huy mở túi."), dict(idea=IDEA.replace(TURN, "Nếu " + TURN)),
    dict(idea=IDEA.replace(ENTRY, "")), dict(idea=IDEA.replace(ENTRY, ENTRY + " " + ENTRY)),
    dict(idea=IDEA.replace(TURN, TURN + " " + TURN)), dict(idea=IDEA.replace(ENTRY, ENTRY.replace("Huy", "Nam"))),
    dict(resolution=CUE.replace("Mẹ", "Nam")), dict(image="Huy đáp lại."),
    dict(extra=["Cảnh một cắt ngay sau khi Huy xuống xe."]), dict(extra=["Không xoa vết hằn đỏ trên tay."]),
    dict(fixed={"Beginning": OPENING}), dict(rule=RULE.replace("giữ trọn", "có thể giữ trọn")),
])
def test_uncertain_overlap_does_not_partially_reorder_the_plan(options):
    beginning, middle, ending = opening_turn(**options)
    assert beginning == options.get("start", OPENING)
    assert PENDING in middle and CHOICE not in middle and ENTRY not in ending


def test_distinct_proposal_still_takes_precedence_over_overlap():
    proposal = "Huy nhìn xuống tay lái."
    assert opening_turn(turn=proposal) == (OPENING, OBSERVED + " " + proposal, CUE)


PURPOSE = ("Huy đạp xe trên đường về nhà với hai túi vải treo hai bên tay lái để mang vải đầu mùa cho mẹ. "
           "Một túi vải trượt ra ngoài làm ghi đông lệch sang trái, buộc Huy phải bóp phanh và chống chân dừng lại.")
DECISION = "Thay vì tiếp tục đạp xe trong bất tiện, Huy quyết định xuống xe và kéo hai quai túi sát vào giữa ghi đông."
DIRECT = PURPOSE.replace(" để mang vải đầu mùa cho mẹ", "")


def purpose_turn(**changes):
    return assemble(**(dict(start=PURPOSE, base=DECISION, full=True) | changes))


@pytest.mark.parametrize("start,base", [
    (PURPOSE, DECISION), (PURPOSE, BASE), (PURPOSE, CHOICE), (DIRECT, DECISION), (START, DECISION), (RIDE, DECISION),
    (PURPOSE, DECISION.split(", ")[1]), (PURPOSE, DECISION.replace("quyết định ", "")),
    (PURPOSE, DECISION.replace("tiếp tục đạp xe trong bất tiện", "đạp tiếp")),
    (PURPOSE.split(". ")[0] + ". " + START.split("tay lái. ")[1], DECISION),
])
@pytest.mark.parametrize("repeat", [True, False])
def test_purpose_and_decision_preserve_prose_and_require_a_performed_change(start, base, repeat):
    sections = purpose_turn(start=start, base=base, turn=base if repeat else None)
    assert sections == (start, base + " " + TURN, ENTRY + " " + CUE)
    for event in ["dắt xe", "lăn thẳng", "đặt hai túi", "xoa vết hằn", "kéo ghế", "Ngồi xuống"]:
        assert " ".join(sections).count(event) == 1


def test_decision_with_another_family_and_decomposed_source():
    def change(text):
        return (text.replace("Huy", "An").replace("Mẹ", "Bố").replace("mẹ", "bố").replace("túi", "giỏ")
                .replace("vải", "cam").replace("bếp", "sân").replace("bàn", "kệ"))

    start, base = change(PURPOSE), change(DECISION)
    sections = purpose_turn(start=start, base=base, rule=change(RULE), resolution=change(CUE),
                            idea=unicodedata.normalize("NFD", change(IDEA)))
    assert sections[1] == base + " " + unicodedata.normalize("NFD", change(TURN))
    assert unicodedata.normalize("NFC", sections[2]) == change(ENTRY + " " + CUE)


@pytest.mark.parametrize("options", [
    dict(start=PURPOSE.replace("Huy đạp", "Nam đạp")), dict(start=PURPOSE.replace("đạp xe", "muốn đạp xe")),
    dict(start=PURPOSE.replace("Huy đạp", "Huy đi bộ để đạp")), dict(start=PURPOSE.replace("Huy đạp", "Nếu Huy đạp")),
    dict(start=PURPOSE.replace("đường về", "sân trường")), dict(start=PURPOSE.replace("hai túi", "ba túi")),
    dict(start=PURPOSE.replace("cho mẹ", "cho Nam")), dict(start=PURPOSE.replace("mang vải", "mang cam")),
    dict(start=PURPOSE.replace("cho mẹ", "cho mẹ rồi mở túi")), dict(start=PURPOSE.replace("để mang", "để dắt xe mang")),
    dict(start=PURPOSE.replace("buộc Huy", "buộc Nam")), dict(start=PURPOSE.replace("sang trái", "sang phải")),
    dict(start=PURPOSE.replace("trượt", "không trượt")), dict(start=PURPOSE.replace("phải bóp", "định bóp")),
    dict(start=PURPOSE + " Huy xuống xe."), dict(start=PURPOSE + " " + ENTRY), dict(start=PURPOSE + " " + TURN),
    dict(base=DECISION.replace("đạp xe", "đi bộ")), dict(base=DECISION.replace("trong bất tiện", "và nhặt túi")),
    dict(base=DECISION.replace("Huy", "Nam")), dict(base=DECISION.replace("quyết định", "chưa quyết định")),
    dict(base=DECISION.replace("quyết định", "có thể")), dict(base=DECISION.replace("xuống xe", "dự định xuống xe")),
    dict(base=DECISION.replace("và kéo", "và mẹ kéo")), dict(base=DECISION.replace("hai quai", "một quai")),
    dict(base=DECISION.replace("vào giữa", "ra ngoài")), dict(base=DECISION + " Huy nhìn mẹ."),
    dict(idea=IDEA.replace("Mẹ muốn ăn", "Nam muốn ăn")), dict(idea=IDEA.replace("Huy xuống", "Huy quyết định xuống")),
    dict(idea=IDEA.replace("Huy dắt", "Huy định dắt")), dict(idea=IDEA.replace("bánh trước lăn", "bánh trước chưa lăn")),
    dict(idea=IDEA.replace(TURN, "")), dict(idea=IDEA.replace(TURN, TURN + " " + TURN)),
    dict(idea=IDEA.replace(ENTRY, "")), dict(idea=IDEA.replace(ENTRY, ENTRY.replace("Huy", "Nam"))),
    dict(idea=IDEA.replace("hai túi lên bàn", "hai túi lên ghế")), dict(image="Huy trả lời mẹ."),
    dict(resolution=CUE.replace("Mẹ", "Bố")), dict(extra=["Cảnh một cắt ngay sau khi Huy xuống xe."]),
    dict(extra=["Không xoa vết hằn đỏ trên tay."]), dict(extra=["Cảnh một chỉ Nam được xuống xe."]),
    dict(fixed={"Beginning": PURPOSE}), dict(rule=RULE.replace("bánh xe lăn thẳng", "bánh xe dừng lại")),
])
def test_purpose_or_decision_alone_cannot_unlock_the_outline(options):
    beginning, middle, ending = purpose_turn(**options)
    assert beginning == options.get("start", PURPOSE)
    assert PENDING in middle and TURN not in middle and ENTRY not in ending


def test_an_unrelated_purpose_does_not_disable_an_already_verified_start():
    opening = RIDE + " Huy nhìn xuống để tìm chỗ đặt chân."
    assert purpose_turn(start=opening, base=BASE) == (opening, BASE + " " + TURN, ENTRY + " " + CUE)


def test_do_not_merge_another_actor_into_the_stop():
    idea = IDEA.replace("chống chân", "Nam chống chân")
    start = PURPOSE.replace("và chống chân", "và Nam chống chân")
    assert PENDING in purpose_turn(idea=idea, start=start)[1]


def test_decision_does_not_overwrite_a_different_proposal():
    proposal = "Huy nhìn xuống tay lái."
    assert purpose_turn(turn=proposal) == (PURPOSE, DECISION + " " + proposal, CUE)


TRIP_HOME = ("Huy đạp xe trên đường về nhà với hai túi vải treo hai bên tay lái để mang quà đầu mùa cho mẹ. "
             "Một túi vải trượt ra ngoài khiến ghi đông lệch hẳn sang trái, buộc Huy phải bóp phanh và chống chân xuống đất.")
CORRECTION = "Huy xuống xe, kéo hai quai túi sát vào giữa ghi đông để khắc phục sự cố."
CROSSING = "Huy dắt xe đi bộ, bánh trước lăn thẳng và hai túi nằm yên cho đến khi vào bếp đặt đồ lên bàn."
PREVIEW = "Huy xoa vết hằn đỏ trên tay, trong khi mẹ thấy vết hằn, kéo ghế bên cạnh mình và nói câu thoại."


def crossing(**changes):
    args = dict(start=TRIP_HOME, base=CORRECTION, turn=CROSSING, resolution=PREVIEW, image=CUE, full=True)
    return assemble(**{**args, **changes})


@pytest.mark.parametrize("thing", ["đồ", "vải", "hai túi"])
@pytest.mark.parametrize("combined", [True, False])
def test_crossing_keeps_the_whole_result_and_one_authored_entry(thing, combined):
    end = dict(resolution=PREVIEW + " " + CUE, image=None) if combined else {}
    result = crossing(turn=CROSSING.replace("đồ", thing), **end)
    assert result == (TRIP_HOME, CORRECTION + " " + TURN, ENTRY + " " + CUE)
    assert " ".join(result).count("kéo ghế") == 1


@pytest.mark.parametrize("repeat", [False, True])
def test_crossing_at_the_end_of_the_choice_field(repeat):
    body = CORRECTION + " " + CROSSING
    assert crossing(base=body, turn=body if repeat else None) == (
        TRIP_HOME, CORRECTION + " " + TURN, ENTRY + " " + CUE)


def test_a_second_performed_gesture_in_the_source_is_not_a_single_chair_cue():
    altered = CUE.replace("thấy vết hằn", "kéo ghế bên cạnh mình và thấy vết hằn")
    assert PENDING in crossing(idea=IDEA.replace(CUE, altered), image=altered)[1]


def test_crossing_is_not_tied_to_a_character_name():
    def other(text):
        return unicodedata.normalize("NFD", text.replace("Huy", "Lâm").replace("bếp", "phòng ăn"))
    args = [TRIP_HOME, CORRECTION, CROSSING, PREVIEW, CUE, IDEA, RULE]
    result = crossing(**dict(zip(("start", "base", "turn", "resolution", "image", "idea", "rule"), map(other, args))))
    assert result == tuple(map(other, [TRIP_HOME, CORRECTION + " " + TURN, ENTRY + " " + CUE]))


@pytest.mark.parametrize("options", [
    dict(idea=IDEA.replace("Huy dắt", "Huy định dắt")),
    dict(idea=IDEA.replace("Huy đặt", "Lan đặt")),
    dict(idea=IDEA.replace("lăn thẳng", "lăn chậm")),
    dict(idea=IDEA.replace(CUE, "Mẹ kéo ghế. " + CUE)),
    dict(idea=IDEA.replace("vải đầu mùa", "xoài đầu mùa")),
    dict(start=TRIP_HOME.replace("trái", "phải")),
    dict(start=TRIP_HOME.replace("cho mẹ", "cho bố")),
    dict(base=CORRECTION.replace("hai quai", "một quai")),
    dict(turn=CROSSING.replace("Huy dắt", "Nam dắt")),
    dict(turn=CROSSING.replace("nằm yên", "đung đưa")),
    dict(turn=CROSSING.replace("đồ", "tiền")),
    dict(turn=CROSSING.replace("bàn.", "bàn rồi đi ra.")),
    dict(resolution=PREVIEW.replace("mẹ thấy", "bố thấy")),
    dict(resolution=PREVIEW.replace("kéo ghế", "không kéo ghế")),
    dict(resolution=PREVIEW.replace("xoa", "nhìn")),
    dict(image=CUE.replace("Ngồi", "Đứng")),
    dict(extra=["Không xoa vết hằn đỏ trên tay."]),
    dict(rule=RULE.replace("Huy đặt vải", "Huy đặt cam")),
])
def test_uncertain_crossing_requires_review_without_inserting_an_entry(options):
    _, middle, ending = crossing(**options)
    assert PENDING in middle and ENTRY not in ending


def test_placeholder_duplicate_also_trims_without_a_boundary_repair():
    clean = crossing(turn=TURN)
    assert clean[1] == CORRECTION + " " + TURN
    assert clean[2] == "Huy xoa vết hằn đỏ trên tay. " + CUE
    assert crossing(turn=TURN, resolution=PREVIEW.replace("mẹ thấy", "bố thấy"))[2].startswith("Huy xoa")
    repeated = IDEA.replace(CUE, "Mẹ kéo ghế. " + CUE)
    assert crossing(turn=TURN, idea=repeated)[2].count("kéo ghế") == 2
    changed = PREVIEW.replace("câu thoại.", "câu thoại rồi đứng lên.")
    assert crossing(turn=TURN, resolution=changed)[2].startswith(changed)


def test_crossing_does_not_replace_a_locked_middle_or_a_different_turn():
    assert crossing(fixed={"Middle": "Giữ phần này."})[1].startswith("Giữ phần này.")
    assert crossing(turn="Huy nhìn hai túi.")[1] == CORRECTION + " Huy nhìn hai túi."


RESERVED_OPENING = ("Huy đạp xe trên đường về, hai túi vải treo hai bên tay lái chứa vải đầu mùa. "
           "Một túi trượt ra ngoài, ghi đông lệch hẳn sang trái khiến Huy phải bóp phanh, chống chân xuống đất.")
RESERVED_PLACED = "Huy đặt hai túi vải lên bàn rồi xoa vết hằn đỏ trên tay."
RESERVED_QUOTE = CUE[CUE.index("“"):]


@pytest.mark.parametrize("variant", [
    "standard", "merged", "ending", "opening", "decision", "crossing", "delivery", "quote", "turn_and_cue",
])
@pytest.mark.parametrize("confirmed", [True, False])
def test_automatic_run_checks_the_saved_turn_before_review_and_outline(drafting, monkeypatch, confirmed, variant):
    client, providers = drafting
    original = providers[0].request_structured

    def respond(request):
        result = original(request)
        if request.stage == "reasoning":
            result.output.missing_information = []
        if request.stage == "planning":
            story = result.output.story_plan
            story.beginning.setup = "Huy đạp xe trên đường về nhà với hai túi vải treo hai bên tay lái."
            story.beginning.key_event = "Một túi trượt ra ngoài, ghi đông lệch sang trái, Huy bóp phanh."
            story.middle.escalation, story.middle.turning_point = BASE, None
            if variant == "merged":
                story.beginning.setup, story.beginning.key_event = INSTRUCTION, None
                story.middle.escalation = COMBINED
            story.ending.resolution, story.ending.final_image = CUE, None
            if variant in ("quote", "turn_and_cue"):
                lead, event = RESERVED_OPENING.split(". ")
                story.beginning.setup, story.beginning.key_event = lead + ".", event
                story.middle.escalation = CHOICE
                story.middle.turning_point = RESERVED_QUOTE if variant == "quote" else TURN + " " + CUE
                story.ending.resolution, story.ending.final_image = RESERVED_PLACED, CUE
            if variant == "delivery":
                lead, event = DELIVERY.split(". ")
                story.beginning.setup, story.beginning.key_event = lead + ".", event
                story.middle.escalation = BALANCE
                story.ending.resolution, story.ending.final_image = JOINED, CUE
            if variant == "crossing":
                lead, event = TRIP_HOME.split(". ")
                story.beginning.setup, story.beginning.key_event = lead + ".", event
                story.middle.escalation, story.middle.turning_point = CORRECTION, CROSSING
                story.ending.resolution, story.ending.final_image = PREVIEW, CUE
            if variant == "decision":
                lead, event = PURPOSE.split(". ")
                story.beginning.setup, story.beginning.key_event = lead + ".", event
                story.middle.escalation = DECISION
            if variant == "opening":
                story.beginning.setup, story.beginning.key_event = RIDE, SHIFT
                story.middle.escalation = OBSERVED
            if variant == "ending":
                story.beginning.setup, story.beginning.key_event = ROAD, None
                story.middle.escalation = ADJUST
                story.ending.resolution, story.ending.final_image = JOINED, CUE
        return result

    monkeypatch.setattr(providers[0], "request_structured", respond)
    providers[1].failure = ProviderUnavailableError("Stop at the first outline request")
    project = start_project(client)
    url = f"/api/projects/{project['id']}"
    idea = IDEA if confirmed else IDEA.replace(TURN, "Huy chưa biết nên dắt xe hay đạp tiếp.")
    source = client.put(url, json={**payload(project), "title": "Vải đầu mùa", "idea": idea,
        "constraints": ["Thời lượng mục tiêu: 120 giây.", RULE], "response_language": "vi"}).json()
    uid = str(uuid4())
    run = url + "/draft-runs/" + uid
    response = client.post(url + "/draft-runs", json={"revision": source["revision"], "request_id": uid})
    assert response.status_code == 200
    candidate = client.get(run + "/candidate").json()["project"]
    reviews = [r for r in providers[0].requests if r.stage == "evaluation"]
    assert client.get(url).json() == source
    assert not providers[2].requests
    if not confirmed:
        assert client.get(run).json()["continue_block_reason"] == "pending_turn"
        assert PENDING in parts(candidate)["Middle"]
        assert not reviews and not providers[1].requests
        return
    if variant == "merged":
        assert parts(candidate)["Beginning"] == START
    if variant == "ending":
        assert parts(candidate)["Beginning"] == ROAD
    if variant == "opening":
        assert parts(candidate)["Beginning"] == RIDE
    if variant == "decision":
        assert parts(candidate)["Beginning"] == PURPOSE
    if variant == "delivery":
        assert parts(candidate)["Beginning"] == DELIVERY
    expected = {"standard": BASE, "merged": CHOICE, "ending": ADJUST, "opening": CHOICE, "decision": DECISION,
                "crossing": CORRECTION, "delivery": BALANCE, "quote": CHOICE, "turn_and_cue": CHOICE}
    expected_turn = OBSERVED if variant == "opening" else TURN
    assert parts(candidate)["Middle"] == expected[variant] + " " + expected_turn
    assert parts(candidate)["Ending"] == ENTRY + " " + CUE
    assert len(reviews) == 1 and expected_turn in reviews[0].input_text
    assert len(providers[1].requests) == 1
    assert json.loads(providers[1].requests[0].input_text)["story_plan"] == candidate["draft"]

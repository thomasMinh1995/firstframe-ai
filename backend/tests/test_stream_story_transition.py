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


def assemble(turn=None, *, idea=IDEA, rule=RULE, start=START, base=BASE, extra=(), fixed=None, full=False):
    ctx = AuthorContext(idea=idea, constraints=[rule, *extra], clarifications=[], pending_questions=[])
    plan = SimpleNamespace(middle=SimpleNamespace(escalation=base, turning_point=turn),
                           ending=SimpleNamespace(resolution=CUE, final_image=None))
    sections = [Section("Beginning", start), Section("Middle"), Section("Ending"), Section("Production Notes")]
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


@pytest.mark.parametrize("merged", [True, False])
@pytest.mark.parametrize("confirmed", [True, False])
def test_automatic_run_checks_the_saved_turn_before_review_and_outline(drafting, monkeypatch, confirmed, merged):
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
            if merged:
                story.beginning.setup, story.beginning.key_event = INSTRUCTION, None
                story.middle.escalation = COMBINED
            story.ending.resolution, story.ending.final_image = CUE, None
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
    if merged:
        assert parts(candidate)["Beginning"] == START
    assert parts(candidate)["Middle"] == (CHOICE if merged else BASE) + " " + TURN
    assert parts(candidate)["Ending"] == ENTRY + " " + CUE
    assert len(reviews) == 1 and TURN in reviews[0].input_text
    assert len(providers[1].requests) == 1
    assert json.loads(providers[1].requests[0].input_text)["story_plan"] == candidate["draft"]

"""Context does not require performance or excuse a missing action."""
import json
from types import SimpleNamespace

import pytest
from test_semantic_outline_review import response, row
from test_semantic_pass_evidence import END, LOCK, START, STATE

from app.application import semantic_review as sr

BIO = "Lan, 25 tuổi, dọn ra ở riêng vào sáng hôm sau."
ACT = "Lan mở hộp."
NEXT = "Lan gấp áo."
CUT = LOCK[:-1] + "," + STATE
BRIEF = f"{BIO} Tối nay, {ACT} {NEXT} {CUT}"


def verify(text=BRIEF, first=START + " " + ACT, last=NEXT + " " + END, link="",
           ids=("1a1", "1a2", "2a1"), provider=None, time="Tối"):
    scenes = [SimpleNamespace(id=str(n), characters="Lan, Hà", action=action, time=time, location="Nhà")
              for n, action in enumerate([first, last], 1)]
    locks = {"final": [text]}
    links = {"1": link, "2": ""}
    result = response([row(scene=2, quote=END, extra_ids=list(ids))], [1, 2])
    if provider is not None:
        def request(r):
            provider.append(r)
            return SimpleNamespace(output=result)
        return sr.review(SimpleNamespace(request_structured=request), locks, scenes, links, [], "vi")
    return sr.bind(result, sr.requirements(locks, 2), scenes, links, [])


@pytest.mark.parametrize("bio", [
    BIO, "Lan, 25 tuổi.", "Lan 25 tuổi.", "Lan, 25 tuổi, sẽ dọn ra ở riêng vào sáng mai.",
    "Lan, 25 tuổi, chuyển nhà vào ngày mai.", "Lan sẽ chuyển nhà vào ngày mai.",
])
def test_no_need_to_stage_background(bio):
    assert not verify(BRIEF.replace(BIO, bio))


def test_mixed_age_clause_keeps_the_action():
    text = "Lan, 25 tuổi, mở hộp. " + NEXT + " " + CUT
    assert not verify(text)
    with pytest.raises(sr.UncertainReview):
        verify(text, ids=["1a1", "2a1"])


def test_single_review_exposes_separate_checks_without_editing_original():
    calls = []
    assert not verify(provider=calls)
    request, = calls
    rule, = json.loads(request.input_text)["requirements"]
    assert rule["text"] == BRIEF
    assert BIO.lower().rstrip(".") in rule["context"]
    assert [v for kind, v in rule["checks"] if kind == "prior"] == ["lan mở hộp", "lan gấp áo"]
    assert {"closing", "after", "state"} <= {k for k, _ in rule["checks"]}


@pytest.mark.parametrize("changes", [
    dict(ids=["2a1"]), dict(ids=["1a2", "2a1"]), dict(ids=["1a1", "1a2"]),
    dict(first=START + " " + NEXT, last=ACT + " " + END),
    dict(first=START + " Lan chưa mở hộp."), dict(first=START + " Hà mở hộp."),
    dict(first=START + " Lan định mở hộp."), dict(first=START + " Lan mở cửa."),
    dict(last=NEXT + " " + END + " Lan trả lời."), dict(link="Lan mang hộp qua cửa."),
    dict(last=NEXT + " Hà đẩy hộp qua cửa. " + END),
    dict(first=START + " " + ACT + " Lan 30 tuổi."), dict(link="Lan, 30 tuổi, nhìn ra cửa."),
    dict(link="Lan không dọn ra ở riêng nữa."), dict(link="Lan dọn ra ở riêng ngay tối nay."),
    dict(link="Lan đã dọn ra ở riêng hôm qua."), dict(link="Lan hủy việc dọn ra ở riêng."),
])
def test_real_obligations_and_uncited_conflicts(changes):
    with pytest.raises(sr.UncertainReview):
        verify(**changes)


@pytest.mark.parametrize("line", ["Hà 30 tuổi.", "Lan 25 tuổi.", "Lan sẽ dọn ra ở riêng vào sáng mai."])
def test_consistent_or_unrelated_background(line):
    assert not verify(link=line)


@pytest.mark.parametrize("required", [
    "Cảnh một Lan dọn ra ở riêng vào sáng hôm sau.", "Phải thấy Lan 25 tuổi.",
    "Lan, 25 tuổi, dọn ra ở riêng ngay hôm nay.", "Lan phải chuyển nhà vào ngày mai.",
    "Lan, 25 tuổi, dọn ra ở riêng vào sáng mai rồi đóng cửa.",
    "Cho thấy Lan chuyển nhà vào ngày mai.", "Lan kéo hai lần.", "Lan bước ra ngoài.",
    "Lan, 25 tuổi, không mở hộp.", "Lan mở hộp rồi mở hộp.",
])
def test_never_exempt_an_explicit_or_mixed_requirement(required):
    with pytest.raises(sr.UncertainReview):
        verify(BRIEF.replace(BIO, required))


def test_future_action_inside_the_planned_timeline_still_needs_support():
    with pytest.raises(sr.UncertainReview):
        verify(BRIEF.replace("Tối nay,", "Sáng hôm sau,"))


def test_later_event_without_time_boundary_is_not_automatically_optional():
    with pytest.raises(sr.UncertainReview):
        verify(BRIEF.replace("Tối nay, ", ""))


def test_context_and_last_line_never_replace_a_precondition():
    text = BIO + " Tối nay, " + ACT + " Sau khi Lan gấp áo, Hà hỏi Lan: “Đi chưa?”. Cắt ngay sau câu hỏi."
    assert not verify(text, ids=["1a2", "2a1"])
    with pytest.raises(sr.UncertainReview):
        verify(text, ids=["1a2"])


def test_metadata_before_premise_keeps_each_visible_part_of_the_brief():
    text = "Phim ngắn khoảng 3 phút, tên Chuyến đi. " + BRIEF
    text = text.replace("Lan", "Minh Anh")
    context, checks = sr.semantic_sources.conditions(text, final=True)
    assert BIO.lower().replace("lan", "minh anh").rstrip(".") in context
    assert [v for k, v in checks if k == "prior"] == ["minh anh mở hộp", "minh anh gấp áo"]


@pytest.mark.parametrize("line", [
    "Lan không phải 25 tuổi.", "Tối nay, Lan dọn ra ở riêng.", "Lan chuyển nhà vào tối nay.",
    "Lan dọn ra ở riêng vào hôm nay.", "Lan dọn ra ở riêng vào tuần sau.",
])
def test_denials_and_changes_of_schedule_block_pass(line):
    with pytest.raises(sr.UncertainReview):
        verify(link=line)


def test_context_does_not_waive_a_later_scene_or_precondition():
    for text in [BRIEF.replace(NEXT, "Sáng mai, Lan gấp áo."),
                 BRIEF.replace(NEXT, "Lan gấp áo. Cảnh hai Lan dọn ra ở riêng."),
                 BIO + " " + ACT + " Sau khi Lan chuyển nhà vào ngày mai, Hà hỏi Lan: “Đi chưa?”. Cắt ngay sau câu hỏi."]:
        with pytest.raises(sr.UncertainReview):
            verify(text)


def test_other_person_with_similar_name_is_not_a_conflict():
    assert not verify(link="Ngọc Lan 30 tuổi.")


def test_numbered_rule_is_never_reclassified_as_background():
    context, checks = sr.semantic_sources.conditions(BRIEF, final=False)
    assert BIO.lower().rstrip(".") not in context
    assert ("action", BIO.lower().rstrip(".")) in checks


@pytest.mark.parametrize("time", ["Sáng hôm sau", "Sáng mai", "Ngày mai"])
def test_next_day_in_scene_time_conflicts_with_present_cut(time):
    with pytest.raises(sr.UncertainReview):
        verify(time=time)


def test_prior_condition_does_not_use_the_final_sentence_itself():
    with pytest.raises(sr.UncertainReview):
        verify(BRIEF.replace(NEXT, "Hà hỏi Lan."), ids=["1a1", "1a2"])


@pytest.mark.parametrize("line", [
    "Lan chưa dọn ra ở riêng.", "Lan không phải 30 tuổi.",
    "Lan không dọn ra ở riêng tối nay.", "Lan chưa chuyển nhà.",
])
def test_absence_now_or_denial_of_a_different_age_is_consistent(line):
    assert not verify(link=line)


@pytest.mark.parametrize("line", [
    "Sáng hôm sau, Lan mở cửa.", "Lan không còn định chuyển nhà.",
    "Lan đã 30 tuổi.", "Lan dọn ra ở riêng lúc này.",
])
def test_premise_and_evening_boundary_cannot_be_overridden_in_a_link(line):
    with pytest.raises(sr.UncertainReview):
        verify(link=line)


@pytest.mark.parametrize("source", ["Lan, 25 tuổi, mở hộp.", "Tối nay, Lan mở hộp."])
def test_keep_valid_evidence_when_source_also_includes_background(source):
    assert not verify(first=START + " " + source)


@pytest.mark.parametrize("source", ["Lan, 30 tuổi, mở hộp.", "Tối nay, Hà mở hộp.",
                                   "Lan, 25 tuổi, chưa mở hộp.", "Sáng mai, Lan mở hộp."])
def test_mixed_source_must_still_match_the_actor_time_and_action(source):
    with pytest.raises(sr.UncertainReview):
        verify(first=START + " " + source)

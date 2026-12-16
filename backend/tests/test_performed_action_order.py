"""A visible consequence follows its cause. One action must not be performed twice."""

from dataclasses import dataclass
from types import SimpleNamespace

import pytest

from app.api.schemas.projects import AuthorContext
from test_projects import project_client  # noqa: F401
from app.application.scene_development import performance_details, timed_beats
from app.application.story_turns import story_sections


@dataclass
class Section:
    title: str
    content: str = ""


BASE = "Mẹ Nam là bà Thu ngồi xuống và khâu cúc. Bà đặt chiếc áo đã sửa lên bàn."
CUE = "Con có đem theo không?"
SINGLE = "Bà Thu đặt chiếc áo đã sửa gọn gàng lên bàn trước mặt Nam."


def assembled(turn, base=BASE):
    closing = f'Bà Thu hỏi: “{CUE}”'
    ctx = AuthorContext(idea=f"Nam dừng tay. {base} {closing}.", clarifications=[], pending_questions=[],
                        constraints=[f"Câu thoại cuối do mẹ nói nguyên văn “{CUE}”. Cắt ngay sau câu này."])
    plan = SimpleNamespace(middle=SimpleNamespace(escalation="Hai người nhìn nhau.", turning_point=turn),
                           ending=SimpleNamespace(resolution=closing, final_image=None))
    fixed = {"Beginning": "Nam dừng tay.", "Middle": base}
    sections = [Section(t) for t in ("Beginning", "Middle", "Ending", "Production Notes")]
    result = story_sections(sections, plan, ctx, fixed, None)
    assert result[0].content == fixed["Beginning"]
    assert result[2].content.endswith(f'“{CUE}”')
    return result[1].content


@pytest.mark.parametrize("turn", [
    SINGLE, "Bà đặt áo đã sửa lên mặt bàn.",
    SINGLE[:-1] + ", chuyển từ việc giúp đỡ sang một lời nhắc nhở trực diện.",
])
def test_no_second_placement_when_the_only_change_is_naming_the_same_actor_or_manner(turn):
    assert assembled(turn) == BASE


def test_a_different_prop_and_a_named_actor_work_too():
    base = "Ông Dũng hạ cuốn sổ xuống ghế."
    assert assembled("Ông Dũng hạ quyển sổ xuống mặt ghế.", base) == base


@pytest.mark.parametrize("turn", [
    SINGLE + " Nam đỡ vạt áo.",
    SINGLE[:-1] + ", Nam đỡ vạt áo.",
    SINGLE[:-1] + " rồi Nam đỡ vạt áo.",
])
def test_preserve_new_response_to_the_placement(turn):
    assert assembled(turn) == BASE + " Nam đỡ vạt áo."


@pytest.mark.parametrize("turn", [
    "Bà Thu đặt áo đã sửa lên bàn khác.", "Bà Thu đặt áo đã sửa lên ghế.",
    "Nam đặt áo đã sửa lên bàn.", "Bà Hồng đặt áo đã sửa lên bàn.",
    "Bà Thu đặt chiếc khăn đã sửa lên bàn.", "Bà Thu đặt áo khác lên bàn.",
    "Bà Thu nhấc áo lên rồi đặt áo đã sửa lên bàn.",
    "Bà Thu đặt áo đã sửa lên bàn lần thứ hai.",
    "Bà Thu đặt lại áo đã sửa lên bàn.", "Bà Thu chưa đặt áo đã sửa lên bàn.",
])
def test_distinct_action_actor_or_intended_repeat_survives(turn):
    assert assembled(turn) == BASE + " " + turn


@pytest.mark.parametrize("base", [
    "Bà Thu chờ bà Hoa. Bà đặt áo đã sửa lên bàn.",
    BASE + " Nam nhấc chiếc áo lên.", "Bà Thu định đặt áo đã sửa lên bàn.",
    "Bà Thu chưa đặt áo đã sửa lên bàn.", "Bà Thu hỏi Nam có đặt áo đã sửa lên bàn không?",
])
def test_no_alias_or_completion_by_guessing(base):
    assert assembled(SINGLE, base) == base + " " + SINGLE


def before(action, line, *, entry="Nam dừng tay bên chiếc áo.", opening=""):
    cast = ["Nam", "Bà Thu"]
    beats = timed_beats([action, "Bà Thu nhìn Nam."], cast, 60, False, True, entry)
    return performance_details(dict(approved_beats=beats, allowed_cast=cast, entry_state=entry,
                                    opening_context=opening), [line, ""], [CUE])[0]


@pytest.mark.parametrize("reaction", [
    "Nam nhìn đường chỉ vừa hoàn thiện rồi ngẩng lên chờ đợi.",
    "Nam nhìn đường chỉ gọn gàng không còn một sợi thừa.",
    "Nam nhìn vào chiếc kéo.", "Nam nhìn đường chỉ mới hoàn tất.",
    "Nam cúi thấp đầu nhìn theo độ căng của sợi chỉ trắng.",
    "Nam nhìn mũi khâu cuối cùng.", "Nam nhìn đường chỉ.",
    "Nam nhìn chiếc áo phẳng phiu không còn nếp nhăn.",
])
def test_result_or_unseen_material_cannot_precede_the_action_that_introduces_it(reaction):
    action = "Bà Thu cầm chiếc kéo rồi cắt sợi chỉ thừa."
    assert not before(action, reaction, opening=action)


def test_cannot_assume_an_outcome_even_after_the_parts_have_appeared():
    assert not before("Bà Thu cắt sợi chỉ thừa.", "Nam nhìn đường chỉ gọn gàng không còn một sợi thừa.",
                      entry="Nam giữ nẹp áo. Đường chỉ còn một sợi thừa.")


@pytest.mark.parametrize("entry,detail", [
    ("Nam nhìn Bà Thu. Chiếc kéo nằm trên bàn.", "Nam nhìn vào chiếc kéo."),
    ("Nam dõi theo tay mẹ. Đường chỉ vừa hoàn thiện.", "Nam nhìn đường chỉ vừa hoàn thiện."),
    ("Nam đặt tay trên vạt áo. Đường chỉ không còn sợi thừa.", "Nam nhìn đường chỉ không còn sợi thừa."),
    ("Nam chờ. Bà Thu đặt kim cạnh cuộn chỉ.", "Nam nhìn chiếc kim."),
    ("Nam chờ.", "Nam xoa ngón tay."),
])
def test_already_visible_state_is_available(entry, detail):
    assert before("Bà Thu thở dài.", detail, entry=entry) == detail + " "


def test_only_the_next_beat_can_react_to_an_introduced_prop():
    cast = ["Nam", "Bà Thu"]
    beats = timed_beats(["Bà Thu lấy chiếc kéo.", "Bà Thu nhìn Nam.", "Bà Thu gật đầu."],
                        cast, 70, False, True, "Nam chờ.")
    line = "Nam nhìn chiếc kéo."
    data = dict(approved_beats=beats, allowed_cast=cast, entry_state="Nam chờ.")
    assert performance_details(data, [line, line, ""], []) == ["", line + " ", ""]


def test_keep_subject_when_new_clause_shares_the_actor():
    assert assembled(SINGLE[:-1] + " rồi mỉm cười.") == BASE + " Bà Thu mỉm cười."


def test_do_not_collapse_across_an_intervening_move_in_the_same_sentence():
    base = BASE[:-1] + ", Nam nhấc chiếc áo lên."
    assert assembled(SINGLE, base) == base + " " + SINGLE


def test_keep_locked_repetition_and_avoid_an_extra_copy():
    base = BASE + " Nam nhìn lại. Bà đặt áo lên ghế."
    assert assembled("Bà Thu đặt chiếc áo lên mặt ghế.", base) == base


def test_lowercase_new_subject_does_not_inherit_actor():
    assert assembled(SINGLE[:-1] + " rồi cậu đỡ vạt áo.") == BASE + " Cậu đỡ vạt áo."


def test_no_repair_of_unrelated_material_added_after_a_placement():
    turn = SINGLE[:-1] + ", Nam nhận ra đường chỉ sắp tuột."
    assert assembled(turn) == BASE + " Nam nhận ra đường chỉ sắp tuột."


@pytest.mark.parametrize("actor,source,expected", [
    ("Lan", "Lan ngón tay chạm vào nếp vải.", "Lan dùng ngón tay chạm vào nếp vải."),
    ("Ông Ba", "Ông Ba bàn tay chạm mép giấy.", "Ông Ba dùng bàn tay chạm mép giấy."),
    ("Lan", "Lan chạm tay vào cúc áo.", "Lan chạm tay vào cúc áo."),
    ("Lan", "Linh ngón tay chạm vào giấy.", "Linh ngón tay chạm vào giấy."),
    ("Lan", "Ngón tay Lan chạm cúc áo.", "Ngón tay Lan chạm cúc áo."),
    ("Lan", "Lan nói: “Lan ngón tay chạm cúc áo.”", "Lan nói: “Lan ngón tay chạm cúc áo.”"),
    ("Lan", "Lan đọc: “Chào. Lan ngón tay chạm cúc áo.”", "Lan đọc: “Chào. Lan ngón tay chạm cúc áo.”"),
])
def test_hand_action_is_complete_before_outline_review(project_client, monkeypatch, actor, source, expected):
    import json
    from uuid import uuid4

    from app.api.routes import projects
    from app.application.ai_provider import ProviderMetadata, StructuredResult
    from test_locked_prop_location import plan

    client, model = project_client
    url, project = plan(client, model, monkeypatch, None)
    outline = client.post(url + "/scene-outline", json={"revision": project["revision"]}).json()
    reviews = []

    class Provider:
        metadata = ProviderMetadata("fake", "scenes", {})

        def request_structured(self, req):
            if req.stage == "outline_cut_review":
                reviews.append(json.loads(req.input_text)["scenes"])
                return StructuredResult(req.response_model(problem=""), "fixture")
            return StructuredResult(req.response_model(closing_speaker="Ông Hải", scenes=[
                dict(title="Chờ", characters=actor if actor == "Lan" else f"Lan, {actor}", action="Lan nhìn chiếc túi. " + source + " Lan dừng tay."),
                dict(title="Đi", characters="Ông Hải, Lan", action="Ông Hải tới gần Lan."),
            ]), "fixture")

    monkeypatch.setattr(projects, "get_scene_provider", Provider)
    result = client.post(url + "/scene-suggestions", json={
        "revision": outline["revision"], "request_id": str(uuid4()), "mode": "list"})
    assert result.status_code == 200
    action = result.json()["scene_proposals"][-1]["scenes"][0]["action"]
    assert expected in action and action == reviews[0][0]["action"]


@pytest.mark.parametrize("base,turn", [
    ("Bà Thu đặt áo lên bàn trước mặt Nam.", "Bà Thu đặt áo lên bàn trước mặt Hà."),
    ("Bà Thu đặt áo lên bàn.", "Bà Thu đặt áo lên bàn và ghế."),
    ("Bà Thu đặt áo lên bàn.", "Bà Thu đặt áo lên bàn, cạnh chiếc túi."),
    ("Bà Thu đặt áo lên bàn.", "Bà Thu đặt áo lên bàn, lần này quay cổ áo về phía Nam."),
])
def test_keep_a_new_destination_or_changed_handling_in_the_proposed_action(base, turn):
    assert assembled(turn, base) == base + " " + turn

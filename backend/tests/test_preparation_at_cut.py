"""The same container has one location at the cut and changes state after serving."""
import json

import pytest

from app.api.routes import projects
from app.application.ai_provider import StructuredResult
from test_projects import develop_project, payload, project_client, start_project  # noqa: F401
from test_staging_scene_evidence import scene, source
from test_dialogue_before_action import BEGIN, NOD, ORDER, QUESTION, check as recording
from test_opening_activity import START, CUT as LETTER, END as OPENED, context as opening
from test_scene_suggestions import SceneProvider, suggest
from app.application.outline_cuts import outline_cut_problem
from app.application.scene_development import _safe_reaction
from app.application.scene_rehearsal import rehearsal

SET = "Linh cầm lấy chiếc cốc trống bằng hai tay và đặt nó xuống sát cạnh khay."
MOVE = "Linh đẩy cốc sữa về phía bà."
END = "Linh buông tay khỏi cốc sữa đã đặt trước bà."
STATE = "Hai cốc còn trên khay và chưa ai uống."


def check(setup, state=STATE, *, target=None, obj="cốc", surface="khay"):
    def rename(line):
        return line.replace("cốc", obj).replace("khay", surface)

    ctx = source("Linh và bà chia phần nước.", "Đúng hai cảnh.", rename(f"Dừng khi {END} {state}"))
    rows = [scene(rename("Linh bưng khay vào."), "Linh"), scene(rename(f"{setup} {MOVE} {END}"), "Linh, Bà Hoa")]
    return outline_cut_problem(ctx, rows, target=target)


@pytest.mark.parametrize("obj,surface", [("bát", "mâm"), ("cốc", "khay")])
@pytest.mark.parametrize("line", [SET, "Linh đặt cốc trống cạnh khay.", "Linh đặt chiếc cốc xuống bên cạnh khay."])
def test_keep_the_promised_pair_on_its_surface(obj, surface, line):
    issue = check(line, obj=obj, surface=surface)
    assert issue and "Cảnh 2" in issue and surface in issue
    assert check(line, target=1, obj=obj, surface=surface) is None
    assert check(line, target=2, obj=obj, surface=surface) == issue


@pytest.mark.parametrize("line", [
    SET.replace("sát cạnh", "trên"), "Linh đặt thìa xuống cạnh khay.",
    "Linh chưa đặt cốc trống cạnh khay.", "Linh nói “Đặt cốc trống cạnh khay.”",
    SET + " Linh đặt lại chiếc cốc lên khay.", SET + " Linh đưa cốc sữa trở lại trên khay.",
    "Linh đặt cốc thứ ba cạnh khay.", "Linh đặt cốc trống cạnh khay khác.",
    "Linh đặt cốc trống cạnh khay và đặt lại cốc trống lên khay."])
def test_keep_valid_locations_and_distinct_objects(line):
    assert check(line) is None
    assert check(SET, state="") is None


INITIAL = "Bà Hoa đặt chiếc bát trống trên mâm."
FILL = "Linh múc nước canh từ bát lớn sang bát trống."
LOOK = "Linh quan sát bát trống."


@pytest.mark.parametrize("fill", [FILL, "Bà Hoa rót sữa vào chiếc bát trống."])
@pytest.mark.parametrize("look", [LOOK, "Bà Hoa hạ tầm mắt xuống bát trống."])
def test_do_not_suggest_or_accept_an_empty_container_after_filling(fill, look):
    cast = ["Linh", "Bà Hoa"]
    known = f"{INITIAL} {fill}"
    assert not _safe_reaction(look, cast, known, {})
    beat = dict(before_cast=cast, action="Linh mời bà.", lead_in="before_2", reaction_slots=4)
    cues = rehearsal({"entry_state": known, "approved_beats": [beat]}, set())
    assert cues["before_2"] and "bát trống" not in " ".join(cues["before_2"])


@pytest.mark.parametrize("before", [
    "", "Linh chưa rót sữa vào bát trống.", "Linh nhớ lời bà dặn múc canh vào bát trống.",
    FILL + " Bà Hoa lấy thêm một bát trống.", "Linh rót sữa vào cốc trống.",
])
def test_keep_valid_reactions(before):
    assert _safe_reaction(LOOK, ["Linh", "Bà Hoa"], INITIAL + " " + before, {})


@pytest.mark.parametrize("solo,cast,last,ok", [
    (True, "Linh", "Linh đặt hộp cạnh kệ.", True),
    (True, "Linh", "Linh đặt hộp cạnh kệ", True),
    (True, "Linh", "Cô đặt hộp cạnh kệ.", True),
    (False, "Linh", "Linh đặt hộp cạnh kệ.", False),
    (True, "Linh, Hà", "Linh đặt hộp cạnh kệ.", False),
    (True, "Hà", "Hà đặt hộp cạnh kệ.", False),
    (True, "Linh", "Hà đặt hộp cạnh kệ.", False),
    (True, "Linh", "Linh đặt sách cạnh kệ.", False),
    (True, "Linh", "Linh đặt hộp lên kệ.", False),
    (True, "Linh", "Linh định đặt hộp cạnh kệ.", False),
    (True, "Linh", "Linh đặt hộp cạnh kệ. Linh bước đi.", False),
    (True, "Linh", "Linh đặt hộp cạnh kệ. Linh đặt hộp cạnh kệ.", False),
])
def test_retry_recognizes_the_authorized_solo_actor_only_at_the_cut(project_client, monkeypatch, solo, cast, last, ok):
    client, _ = project_client
    p = start_project(client)
    url = f"/api/projects/{p['id']}"
    end, second = "Cô đặt hộp cạnh kệ.", "Bà Hà nhìn Linh. Bà Hà kéo ghế."
    first = "Linh làm việc ở bàn. Linh cầm hộp. "
    who = " chỉ có Linh và" if solo else ""
    p = client.put(url, json={**payload(p), "response_language": "vi", "idea": "Linh làm việc ở bàn. Linh dọn sách cùng mẹ.",
        "constraints": ["Đúng hai cảnh.", f"Cảnh một{who} dừng khi cô đặt hộp cạnh kệ.",
                        "Cảnh hai kết khi bà Hà kéo ghế."]}).json()
    outline = develop_project(client, p)
    outline = client.post(url + "/scene-outline", json={"revision": outline["revision"]}).json()
    calls = []

    class Provider(SceneProvider):
        def request_structured(self, request):
            if request.stage == "outline_cut_review":
                return StructuredResult(request.response_model(problem=""), "review")
            data = json.loads(request.input_text)
            calls.append(data)
            retry = len(calls) > 1
            return StructuredResult(request.response_model(scenes=[
                dict(title="Kệ", characters=cast if retry else "Hà", action=first + (last if retry else end)),
                dict(title="Ghế", characters="Linh, Bà Hà", action="Bà Hà ra về." if retry else second),
            ]), "test")

    monkeypatch.setattr(projects, "get_scene_provider", Provider)
    response, _ = suggest(client, outline)
    assert len(calls) == 2 and calls[-1].get("preserve_scenes") == [2]
    if not ok:
        assert response.status_code == 422, response.text
    else:
        assert response.status_code == 200, response.text
        rows = response.json()["scene_proposals"][-1]["scenes"]
        assert [s["action"] for s in rows] == [first + end, second]


def page_problem(try_move, *, early_shadow=False):
    stop = "bà Thư dừng dịch vở và giữ tay trên trang đang xem."
    shade = "Tấm rèm chắn ánh nắng."
    ctx = source("Bà Thư mang vở tới thử tìm chỗ đọc. " + shade, "Cảnh một kết khi " + stop)
    steps = [try_move, shade] if not early_shadow else [shade, try_move]
    text = " ".join(["Bà Thư mang cuốn vở đến.", *steps, "Bà Thư dịch vở thêm một lần.", "B" + stop[1:]])
    return outline_cut_problem(ctx, [scene(text, "Bà Thư, Quân")])


@pytest.mark.parametrize("first", [
    "Bà Thư lật mở trang vở và đưa nó ra phía cửa.",
    "Bà Thư mở cuốn vở rồi khẽ dịch nó sang bên.",
    "Bà Thư giở vở và dời nó tới bên đèn.",
    "Bà Thư nhích cuốn vở sang trái một đoạn.", "Bà Thư khẽ nhích vở về phía cửa.",
])
def test_a_direct_first_attempt_precedes_the_obstacle_even_if_retried(first):
    assert not page_problem(first)
    assert page_problem(first, early_shadow=True)


@pytest.mark.parametrize("line", [
    "Bà Thư lật mở trang vở.", "Bà Thư giở vở rồi nhìn nó.",
    "Bà Thư định nhích vở sang trái.", "Quân nhích vở về phía cửa.", "Bà Thư nhích tờ báo ra xa.",
    "Bà Thư nhích vở.", "Bà Thư nhích bìa vở sang trái.", "Bà Thư chưa nhích cuốn vở sang trái.",
    "Bà Thư bảo Quân nhích vở sang trái.", "Quân nói “Bà Thư nhích vở sang trái”.",
    "Bà Thư lật mở trang báo và đưa nó ra phía cửa.", "Quân mở vở rồi dịch nó sang trái.",
    "Bà Thư lật mở trang vở và chưa đưa nó ra phía cửa.", "Bà Thư mở vở rồi định đưa nó ra.",
    "Bà Thư mở vở và Quân đưa nó về phía đèn.", "Bà Thư mở vở và bìa rồi dịch nó ra xa.",
    "Bà Thư lật mở trang vở. Bà Thư đưa nó sang bên.", "Bà Thư mở vở rồi đưa nóc hộp về phía đèn.",
    "Bà Thư nói “Bà Thư lật mở trang vở và đưa nó sang trái”."])
def test_later_movement_cannot_replace_an_unverified_attempt(line):
    assert page_problem(line)


@pytest.mark.parametrize("who", ["Lan", "Lan định", "Lan chưa", "Ông Hải", "Ông Hải nhờ Lan"])
@pytest.mark.parametrize("gesture", ["chạm tay vào màn hình để bắt đầu thu", "bấm nút ghi âm", "nhấn nút Bắt đầu ghi",
                                     "bấm nút ghi âm rồi nhìn đàn hai lần"])
@pytest.mark.parametrize("consent", [NOD, "Ông Hải nhìn đàn rồi gật đồng ý.", "Ông Hải nhìn đàn và nói lời đồng ý."])
def test_only_the_authorized_recorder_starts_after_consent(who, gesture, consent):
    order = ORDER.replace(NOD, consent)
    start = f"{who} {gesture}."
    assert (recording(QUESTION, order.replace(BEGIN, start)) is None) is (who == "Lan")
    assert recording(QUESTION, start + " " + order.replace(BEGIN, ""))
    assert bool(recording(QUESTION, order.replace(BEGIN, start + " " + BEGIN))) is (who in {"Lan", "Ông Hải"})


@pytest.mark.parametrize("touch", ["nhìn nút Bắt đầu ghi", "chạm tay lên màn hình", "chạm vào màn hình để chuẩn bị thu",
                                    "chạm vào màn hình để bắt đầu thu nhưng máy không chạy", "bấm nút ghi âm hai lần",
                                    "nhấn nút Bắt đầu ghi lần nữa", "bấm nút ghi âm rồi bấm lại nút ghi âm",
                                    "bấm nút ghi âm liên tiếp hai lần", "bấm nút ghi âm lần thứ ba", "bấm nút thu trên màn hình hai lần"])
def test_touch_without_a_recorded_action_does_not_count(touch):
    assert recording(QUESTION, ORDER.replace(BEGIN, f"Lan {touch}."))
    assert recording(QUESTION, ORDER.replace(BEGIN, "Lan chạm vào màn hình để bắt đầu thu."), count="")
    for denied in ("Ông Hải chưa gật đồng ý.", "Lan nói lời đồng ý.", "Ông Hải chưa nói lời đồng ý.", "Ông Hải định nói lời đồng ý."):
        assert recording(QUESTION, ORDER.replace(NOD, denied))


@pytest.mark.parametrize("lead,ok", [
    (START[:-1], True), ("Lan ngồi làm việc ở bàn ngoài hiên", True), ("Lan đang làm việc tại bàn ngoài hiên", True),
    ("Lan chưa làm việc ở bàn ngoài hiên", False), ("Lan làm việc ở phòng khách", False),
    ("Lan làm việc ở bàn ngoài hiên khác", False), ("Ông Hải làm việc ở bàn ngoài hiên", False),
])
def test_coordinated_verb_after_an_explicit_opening_place(lead, ok):
    rows = [scene(f"{lead} và gõ bàn phím. {LETTER}"), scene(OPENED)]
    assert (outline_cut_problem(opening(), rows) is None) is ok
    rows[0].action = "Ông Hải bước vào. " + rows[0].action
    assert outline_cut_problem(opening(), rows)

"""Regression fixtures independent of the evaluation briefs."""
import json

import pytest

from app.api.routes import projects
from app.application.outline_cuts import outline_cut_problem
from test_dialogue_before_action import ORDER, QUESTION, SOUND
from test_family_story_turns import LOCKS, create, instrument, parts
from test_pre_cut import GIVE, STOP, scene as listening
from test_projects import develop_project, payload, project_client, start_project  # noqa: F401
from test_scene_suggestions import SceneProvider, StructuredResult, suggest
from test_staging_scene_evidence import ASK, BEGIN, END, NOD, RULE, scene, source


OPEN = "Lan mở ứng dụng thu âm."
SET = "Lan đặt máy đã mở ứng dụng thu âm xuống bàn."
LISTEN = source("Cảnh hai, Lan đưa máy nghe nhạc cho mẹ. Bà tự chọn nghe bản nhạc. Cắt ở nốt đàn đầu tiên vang lên.")
LAST_CUE = "Cảnh ba, Lan đưa máy cho bố. Ông tự chọn nghe nhạc. Cắt ở nốt đàn đầu tiên vang lên."
BY_TOUCH = "Bà Hà tự chọn nghe bản nhạc bằng cách chạm vào màn hình."
PRESS = "Bà Hà tự dùng ngón tay cái chạm vào nút phát."
OFFER_DEVICE = "Lan cầm máy nghe nhạc đưa về phía bà Hà."
RECEIPT = "Bà Hà nhận chiếc máy nghe nhạc từ tay con gái."
HANDS = "Lan đưa máy nghe nhạc ra phía trước và trao nó vào hai bàn tay chai sạn của bà Hà."
REACH = "Lan cầm máy nghe nhạc lên từ mặt bàn gỗ và đưa về phía bà Hà."
ACCEPT = "Bà Hà nhận lấy máy nghe nhạc từ tay Lan với đôi bàn tay lạnh."
HANDOFF = "Lan cầm máy nghe nhạc từ trên bàn lên và đưa máy nghe nhạc về phía bà Hà."
TAKEN = "Bà Hà cầm lấy chiếc máy nghe nhạc từ tay Lan."
RECEIVE = ("nhận", "đón lấy", "đón nhận", "đỡ lấy", "tiếp lấy")
WAITING = [f"Lan đưa máy nghe nhạc {to} bà Hà đang ngồi chờ sẵn." for to in ("cho", "về phía")]
TAP = "Bà Hà chạm ngón tay vào màn hình máy nghe nhạc để phát lại."
HAND = "Bàn tay của bà chạm vào màn hình và tự chọn nghe bản nhạc."
EXTEND = "Lan nhấc máy nghe nhạc lên và đưa hai tay cầm máy nghe nhạc hướng về phía bà Hà."
CRADLE = "Bà Hà nhận máy nghe nhạc và đỡ lấy thân máy bằng cả hai bàn tay."
FINISHED = "Ông Hải đánh đàn xong."
POINT = "Ông Hải đưa tay chỉ vào màn hình."


def playback(action, first="Lan ngồi.", cast="Lan, Bà Hà", **kwargs):
    return outline_cut_problem(LISTEN, [scene(first, cast), scene(f"{action} {STOP}", cast)], **kwargs)


class TestPlayback:
    @pytest.mark.parametrize("press", [
        "Ngón cái của bà Hà chủ động nhấn vào biểu tượng phát lại.", "Ngón tay run run của bà Hà chạm nút phát.",
        HAND, HAND.replace("của bà", "chai sần của bà"), HAND.replace("của bà", "nhăn nheo của bà Hà"),
        "Bà Hà cúi đầu nhìn xuống màn hình và chạm ngón tay cái vào nút phát lại trên màn hình.",
        TAP, PRESS, BY_TOUCH, "Bà chạm ngón tay trỏ lên nút nghe.", "Bà Hà tự nhấn nút phát.", "Bà Hà nhấn chọn mục phát lại.",
        "Bà Hà tự chọn nghe bản nhạc bằng cách chạm ngón tay vào nút phát lại.",
        "Bà Hà bấm nút phát trên máy nghe nhạc.", "Ngón tay của bà Hà chạm nút phát trên màn hình thiết bị.",
        "Ngón tay bà Hà chạm vào nút phát.", "Đầu ngón trỏ bà Hà bấm nút phát.",
        "Ngón tay bà Hà chạm vào màn hình máy nghe nhạc để phát lại.",
    ])
    @pytest.mark.parametrize("give", [
        GIVE, f"{EXTEND} {CRADLE}", f"{EXTEND} {TAKEN}", f"{GIVE} {CRADLE}", "Lan cầm máy nghe nhạc lên và đưa máy nghe nhạc cho mẹ.", f"{REACH} {ACCEPT}", f"{HANDS} {RECEIPT}", f"{OFFER_DEVICE} {RECEIPT}",
        "Lan cầm chiếc máy nghe nhạc từ trên bàn lên và đưa cho bà Hà.",
        *[f"{offer} {take}" for offer in (GIVE, HANDOFF, REACH, *WAITING) for take in (
            TAKEN, "Bà Hà cầm máy nghe nhạc từ tay Lan sang và đặt lên lòng bàn tay.",
            "Bà Hà cầm thiết bị từ tay Lan.", "Bà Hà nhận máy nghe nhạc vừa được trao từ tay Lan.",
            "Bà Hà nhận lấy thiết bị từ tay Lan.", "Bà Hà nhận thiết bị.", *[RECEIPT.replace("nhận", v) for v in RECEIVE])],
        f"{GIVE} Lan hạ tầm mắt xuống máy nghe nhạc. Bà Hà quan sát chiếc máy nghe nhạc. {RECEIPT}",
        f"{GIVE} Bà Hà nhận máy nghe nhạc và cầm thiết bị trong lòng bàn tay.", f"{OFFER_DEVICE} Bà Hà nhận máy nghe nhạc bằng cả hai tay.",
        f"{GIVE} Bà Hà nhận lấy thiết bị và đặt xuống lòng bàn tay nhăn nheo.",
        f"{WAITING[0]} Bà Hà cầm lấy chiếc máy nghe nhạc bằng đôi bàn tay lạnh và nhìn xuống.",
        "Lan giơ máy nghe nhạc về phía trước. Bà Hà đưa tay ra nhận lấy chiếc máy nghe nhạc.",
    ])
    def test_listener_may_use_a_finger_after_receiving_the_device(self, give, press):
        assert not playback(f"{give} {press}")

    @pytest.mark.parametrize("action", [
        *[f"{EXTEND} {receive} {PRESS}" for receive in ("", CRADLE.replace("Hà", "Tú"), CRADLE.replace("máy nghe nhạc", "loa"),
            CRADLE.replace("thân máy", "thân máy khác"), CRADLE.replace("đỡ lấy", "đổi lấy"), CRADLE.replace("nhận", "sắp nhận"))],
        *[f"{lead} {CRADLE} {PRESS}" for lead in (EXTEND.replace("Hà", "Tú"), EXTEND.replace("Lan", "Hà"),
            EXTEND.replace("cầm máy nghe nhạc", "cầm loa"), EXTEND.replace("nhấc", "sắp nhấc"))],
        f"{EXTEND} {CRADLE} Bà Hà cúi đầu nhưng Lan chạm ngón tay vào nút phát.",
        f"{EXTEND} {PRESS} {CRADLE}", f"{EXTEND} {CRADLE} {PRESS} {PRESS}", f"{EXTEND} {CRADLE} Lan nhấn nút nghe.",
        f"{HANDS} {PRESS}", f"{HANDS} {RECEIPT} Ngón tay run run của Lan chạm nút phát.",
        f"{HANDS.replace('bà Hà', 'bà Mai')} {RECEIPT} {PRESS}", f"{HANDS} {RECEIPT} {PRESS} {PRESS}",
        *[f"{GIVE} Ngón tay {subject}." for subject in (
            "Lan nhấn nút phát", "bà Hà chạm màn hình", "bà Hà nhấn nút phát hai lần",
            "bà Hà chưa bấm nút phát", "bà Hà định nhấn nút phát", "bà Hà nhìn nút phát")],
        *[f"{GIVE} Bà Hà {bad}. {PRESS}" for bad in (
            "cầm máy nghe nhạc từ tay bà Hồng", "chưa cầm máy nghe nhạc từ tay Lan",
            "cầm máy nghe nhạc từ tay Lan và đặt lên lòng bàn tay của Lan", "cầm máy nghe nhạc từ tay Lan sang và trao lại cho Lan")],
        *[f"{lead} Bà Hà cầm máy nghe nhạc. {PRESS}" for lead in (HANDOFF, REACH)],
        GIVE + " Ngón cái của bà Hồng nhấn nút phát.", GIVE + " Ngón tay của bà Hà nhấn nút phát hai lần.",
        GIVE + " Ngón cái của Lan nhấn nút phát.", GIVE + " Ngón cái của bà Hà chưa nhấn nút phát.",
        "Lan giơ máy nghe nhạc về phía trước. " + PRESS, "Lan giơ hộp về phía trước. " + RECEIPT + " " + PRESS,
        *[f"{offer} {act}" for offer in (HANDOFF, REACH, OFFER_DEVICE, *WAITING) for act in (
            PRESS, f"{PRESS} {TAKEN}", f"{TAKEN} Lan nhấn nút phát.", f"{PRESS} {RECEIPT}", f"{RECEIPT} Lan bấm nút phát.",
            *[f"{bad}. {PRESS}" for bad in (
                "Bà Hà nhận máy nghe nhạc vừa được trao từ tay An", "Bà Hà nhận hộp", "Bà Hà cầm lấy hộp từ tay Lan", "Bà Hà cầm lấy máy nghe nhạc từ tay An",
                "Bà Hà chưa cầm lấy máy nghe nhạc", "Bà Mai cầm lấy máy nghe nhạc", "Bà Hồng nhận lấy máy nghe nhạc",
                "Bà Hà nhận lấy hộp", "Bà Hà chưa nhận máy nghe nhạc", "Bà Hồng nhận máy nghe nhạc")])],
        f"{RECEIPT} {OFFER_DEVICE} {PRESS}", f"{WAITING[0].replace('bà Hà', 'bà Nga')} {RECEIPT} {PRESS}",
        f"Lan cầm hộp đưa về phía bà Hà. {RECEIPT} {PRESS}", f"{OFFER_DEVICE} {RECEIPT} {GIVE} {PRESS}",
        *[f"{GIVE} {HAND.replace('của bà', who)}" for who in ("của Lan", "của bà Nga", "của bà chưa", "của bà định")],
        *[f"{GIVE} {who} {take} {item} từ tay Lan. {play}" for take in ("nhận lấy", "cầm") for play in (HAND, PRESS) for who, item in (
            ("Ông Hải", "máy nghe nhạc"), ("Bà Hà", "hộp bút"), ("Lan", "máy nghe nhạc"), ("Bà Hà", "thiết bị khác"), ("Bà Nga", "thiết bị"))],
        *[f"{GIVE} {gap}. {RECEIPT} {HAND}" for gap in ("Lan đổi máy", "An nhìn máy nghe nhạc",
            "Bà Hà nhìn chiếc bút", "Lan nhìn máy nghe nhạc rồi bấm phát")],
        *[f"{GIVE} {act.replace('nhận', v)}. {HAND}" for v in RECEIVE for act in ("Bà Hà nhận thiết bị và đặt xuống lòng bàn tay của Lan",
            "Bà Hà nhận máy nghe nhạc rồi đưa lại cho Lan", "Bà Nga nhận thiết bị", "Bà Hà chưa nhận thiết bị",
            "Lan đổi máy. Bà Hà nhận thiết bị", "Bà Hà nhận thiết bị. Bà Hà nhận thiết bị")],
        f"{GIVE} Bà Hà chưa nhận máy nghe nhạc. {HAND}", f"{GIVE} Bà Hà nhận hộp bút từ tay Lan. {PRESS}",
        f"{GIVE} {RECEIPT} {RECEIPT} {HAND}", f"{GIVE} {PRESS} {RECEIPT}", f"{GIVE} {HAND} Lan gật đầu.",
        f"{GIVE} {HAND.replace('bản nhạc', 'tin nhắn')}", f"{GIVE} {HAND.replace('và tự', 'và Lan tự')}",
        *[f"{GIVE} {a} {b}" for a in (TAP, BY_TOUCH, HAND) for b in (a, PRESS, RECEIPT)],
        *[f"{a} {GIVE} {b}" for a in (TAP, BY_TOUCH, HAND) for b in (a, PRESS)], f"{GIVE} {TAP} Bà Hà ngồi.",
        *[f"{GIVE} {TAP.replace(a, b)}" for a, b in (("Bà Hà", "Lan"), ("máy nghe nhạc", "máy ảnh"),
            ("chạm", "định chạm"), (" để phát lại", ""), (" để phát lại", " để chuẩn bị phát lại"))],
        PRESS + " " + GIVE, GIVE + " Bà Hồng nhận máy rồi bấm nút phát.", GIVE + " Lan nhấn chọn mục phát lại.",
        GIVE + " Lan nhấn nút phát.", *[f"{GIVE} Bà Hà {bad}." for bad in (
            "định tự bấm nút phát", "cầm máy rồi Lan đỡ tay và bấm nút phát", "mở máy và Lan nhận lại rồi bấm nút phát",
            "tự chọn nghe nhưng nhờ Lan phát bằng cách bấm nút phát", "cầm máy và chờ Lan tự bấm nút phát", "nhờ Lan bấm nút phát",
            "chưa chạm ngón tay vào nút phát", "nhìn nút phát", "bấm nút phát hai lần", "định nhấn chọn mục phát lại")],
        *[f"{GIVE} {tap} {other}." for tap in ("Bà Hà bấm nút phát trên", "Ngón tay của bà Hà chạm nút phát trên màn hình")
            for other in ("máy nghe nhạc khác", "chiếc điện thoại", "thiết bị thứ hai", "loa", "máy ghi âm")],
        *[f"{GIVE} Bà Hà {first}. {PRESS}" for first in ("bấm nút phát", "nhấn chọn mục phát lại")],
        "Lan đưa máy nghe nhạc cho bà Hồng. Bà Hà bấm nút phát.", "Lan cầm bìa nhạc và đưa cho bà Hà. Bà Hà bấm nút phát.",
        *[f"{GIVE} Bà Hà nhận {item}. {PRESS}" for item in ("điện thoại", "chiếc loa", "máy ảnh")],
        *[f"{GIVE} Bà Hà bấm nút phát {suffix}." for suffix in ("ở máy nghe nhạc khác", "bốn lần", "lần nữa",
            "lần thứ hai", "lần thứ ba", "liên tiếp hai lần", "lại trên màn hình hai lần", "rồi bấm lại nút phát")],
        f"{GIVE} {PRESS} Lan nhấn lại nút phát.",
    ])
    def test_evidence_cannot_be_borrowed_from_a_different_person_or_object(self, action):
        assert playback(action)

    def test_a_count_does_not_switch_the_listener_to_the_father(self):
        assert not playback(f"{GIVE} Bà Hà nhận chiếc máy nghe nhạc. Bà Hà nhấn nút phát ở máy nghe nhạc.")
        assert not playback(f"{GIVE} {PRESS} Bà Hà chưa bấm lại nút phát.")
        assert all(not playback(f"{GIVE} Bà Hà bấm nút phát rồi nhìn Lan {n}.") for n in ("lần nữa", "hai lần"))
        assert not playback(f"{GIVE} Bà Hà xếp ba tấm ảnh rồi bấm nút phát.", cast="Lan, Bà Hà, Ba")
        assert playback(f"{GIVE} Bà Hà xếp ảnh rồi Ba ngồi xuống và bấm nút phát.", cast="Lan, Bà Hà, Ba")

    @pytest.mark.parametrize("tap", [HAND, TAP, "Bà bấm nút phát.", "Bà Hà chạm ngón tay vào nút nghe."])
    def test_playback_requires_a_single_actor_and_sound_in_the_correct_scene(self, tap):
        for tail in (".", ", rồi lặng im.", ", " + STOP + " Lan cười.", ", " + STOP + " " + STOP):
            assert outline_cut_problem(LISTEN, [listening("Lan ngồi."), listening(f"{GIVE} {tap[:-1]}{tail}")])
        assert playback(f"{GIVE} {tap}", cast="Lan, Bà Hà, Bà Hồng")
        assert playback(f"{GIVE} {PRESS}", tap, target=1)
        assert not playback(f"{GIVE} {PRESS}", tap, target=2)

    @pytest.mark.parametrize("who,ok", [("Ông Hải", True), ("Ông Tư", False), ("Lan", False)])
    def test_listener_identity_from_the_author_with_or_without_proposed_cast(self, who, ok):
        ctx = source("Lan tập đàn.", RULE, LAST_CUE)
        for cast in ("", f"Lan, {who}"):
            rows = [scene(QUESTION, ""), scene(ORDER, ""), scene(f"Lan đưa máy cho bố. {who} tự bấm nút phát. {STOP}", cast)]
            assert (outline_cut_problem(ctx, rows, target=3) is None) is ok


class TestRecording:
    @pytest.mark.parametrize("before,ok", [
        *[(f"{ask}. {OPEN}", True) for ask in ("Lan nhìn ông Hải và nhờ ông cho thu lại một tiếng đàn ngoài sân",
           "Lan nhìn ông Hải và mở lời nhờ ông cho thu lại tiếng đàn", "Lan nhìn sang ông Hải rồi khẽ mở lời xin ông cho ghi âm tiếng đàn",
           "Lan nhìn ông Hải rồi cất lời nhờ ông cho thu tiếng đàn", "Lan ngồi xuống. Cô nhìn ông Hải và mở lời nhờ ông cho thu tiếng đàn")],
        ("Lan nhìn ông Hải và nhờ ông cho thu tiếng đàn rồi mở ứng dụng thu âm.", True),
        ("Lan nói với bố để nhờ ông cho thu tiếng đàn. Lan chạm tay mở màn hình và bật trình ghi âm.", True),
        *[(f"{lead} để nhờ ông cho thu tiếng đàn. {OPEN}", False) for lead in (
           "Lan định nói với bố", "Lan nói với mẹ", "Ông Hải nói với bố", "Lan nhìn bố")],
        *[(f"{lead} cho thu tiếng đàn. {OPEN}", False) for lead in (
            "Lan nhìn ông Hậu rồi nhờ ông", "Lan nhìn ông Hải rồi định nhờ ông", "Lan nhìn ông Hải và nói cô sẽ nhờ ông",
            "Ông Hải nhìn Lan rồi nhờ ông", "Cô nhìn ông Hải và mở lời nhờ ông")],
        *[(f"Lan nhìn ông Hải và nhờ ông cho thu {wrong}. {OPEN}", False) for wrong in ("tiếng suối", "hộp đàn")],
        (OPEN + " Lan nhìn ông Hải và mở lời nhờ ông cho thu tiếng đàn.", False),
        ("Lan nhìn ông Hải và nhờ ông cho thu tiếng đàn. Ông Hải gật đầu. " + OPEN, False),
        *[(f"{QUESTION} Lan {act}.", True) for act in ("cầm chiếc máy trên tay phải và khởi động ứng dụng thu âm",
            "mở sẵn trình ghi âm", "khởi chạy phần mềm thu âm", "bật trình ghi âm",
            "chạm vào ứng dụng thu âm", "mở màn hình và chạm vào ứng dụng ghi âm")],
        *[(f"{QUESTION} Lan {act}.", False) for act in ("khởi động máy", "khởi động ứng dụng vẽ", "bật máy", "định mở sẵn trình ghi âm",
            "định chạm vào ứng dụng thu âm", "chỉ nhìn ứng dụng thu âm", "chạm vào ứng dụng vẽ")], (f"{QUESTION} Ông Hải khởi động ứng dụng thu âm.", False),
        (f"Lan khởi động ứng dụng thu âm. {QUESTION} {OPEN}", False), (f"{OPEN} {QUESTION}", False),
        (f"Lan chạm vào biểu tượng ứng dụng thu âm để mở ứng dụng. {QUESTION}", False),
        *[(f"{lead}{QUESTION} {OPEN}", True) for lead in ("", "Lan chưa mở ứng dụng thu âm. ", "Lan mở cửa. ")],
        ("Lan mở ứng dụng thu âm rồi nhờ bố cho thu tiếng đàn.", False), ("Lan nhờ bố cho thu tiếng đàn rồi mở ứng dụng thu âm.", True),
        (f"{QUESTION} Lan đặt chiếc máy lên bàn. {OPEN}", False), (f"{QUESTION} {OPEN} Lan đặt máy xuống bàn.", False),
        (f"{QUESTION} Lan đặt sách xuống bàn. {OPEN}", True),
        *[(f"{QUESTION} Ngón tay {who} chạm vào biểu tượng trình ghi âm.", who in ("Lan", "của Lan"))
          for who in ("Lan", "của Lan", "ông Hải", "của ông Hải", "Lan chưa", "Lan định", "Lan Anh")],
        (f"Ngón tay Lan chạm vào biểu tượng ứng dụng thu âm. {QUESTION}", False),
        (f"{QUESTION} Đầu ngón tay trỏ của Lan nhấn biểu tượng trình thu âm.", True),
        (f"{QUESTION} Ngón trỏ Lan chạm vào biểu tượng trình vẽ.", False),
        (f"{QUESTION} Ngón tay chạm vào biểu tượng ứng dụng thu âm.", False),
        (f"{QUESTION} Ngón tay Lan chạm vào biểu tượng trình thu âm. {OPEN}", False),
    ])
    def test_permission_precedes_the_authored_preparation(self, before, ok):
        ctx = source(ASK + " Cô chuẩn bị máy, đợi bố đồng ý.", "Cảnh một kết khi " + SET, RULE + " " + END)
        rows = [scene(f"{before} {SET}"), scene(ORDER)]
        assert (outline_cut_problem(ctx, rows, target=1) is None) is ok
        assert not outline_cut_problem(ctx, rows, target=2)

    @pytest.mark.parametrize("join", [". ", ", "])
    def test_retry_preserves_the_performance_and_playback_after_a_bad_opening(self, project_client, monkeypatch, join):
        client, _ = project_client
        p = start_project(client)
        url = f"/api/projects/{p['id']}"
        constraints = ["Phim 2–3 phút, đúng ba cảnh.", "Cảnh một kết khi " + SET, RULE + " Ông đánh đàn một lần. " + END, LAST_CUE]
        brief = dict(payload(p), idea=ASK + " Cô chuẩn bị máy, đợi bố đồng ý.", constraints=constraints, response_language="vi")
        revision = develop_project(client, client.put(url, json=brief).json())["revision"]
        outline = client.post(url + "/scene-outline", json={"revision": revision}).json()
        inputs = []
        play = "Lan đưa máy cho bố. Ông Hải tự dùng tay trái bấm nút phát"

        class Provider(SceneProvider):
            def request_structured(self, request):
                if request.stage == "outline_cut_review":
                    return StructuredResult(request.response_model(problem=""), "test")
                assert "Record button" in request.instructions
                inputs.append(json.loads(request.input_text))
                actions = ([f"{OPEN} {QUESTION} {SET}", ORDER, play + join + STOP] if len(inputs) == 1 else
                           [f"{QUESTION} {OPEN} {SET}", "Lan đổi đàn.", "Lan rời đi."])
                return StructuredResult(request.response_model(scenes=[
                    dict(title="Đàn", characters="Lan, Ông Hải", action=a) for a in actions]), "test")

        monkeypatch.setattr(projects, "get_scene_provider", Provider)
        response, _ = suggest(client, outline)
        assert len(inputs) == 2 and inputs[1].get("preserve_scenes") == [2, 3]
        assert response.status_code == 200, response.text
        assert [s["action"] for s in response.json()["scene_proposals"][-1]["scenes"]] == [f"{QUESTION} {OPEN} {SET}", ORDER, play + ". " + STOP]

    @pytest.mark.parametrize("signal,ok", [
        *[(f"Ông Hải giơ {hand} ra hiệu dừng.", True) for hand in ("tay", "một tay", "tay còn lại lên", "một tay,")],
        ("Ông Hải đưa tay lên làm dấu hiệu dừng lại.", True), ("Ông Hải nhấc tay làm hiệu cho Lan ngừng thu.", True),
        ("Ông Hải giơ một bàn tay lên cao để ra hiệu dừng.", True), ("Ông Hải giơ một bàn tay ra hiệu chờ.", False),
        ("Lan giơ một bàn tay ra hiệu dừng.", False), ("Ông Hải định giơ một tay ra hiệu dừng.", False),
        *[(f"Ông Hải giơ tay {link} Lan ra hiệu dừng.", False) for link in ("còn", "nhưng", "chờ", "và")],
        *[(f"Ông Hải giơ tay ra hiệu {cue}.", False) for cue in ("bắt nhịp", "chưa dừng", "cho Lan chưa dừng")],
        ("Ông Hải đưa tay làm dấu hiệu bắt nhịp.", False), ("Ông Hải giơ bàn tay, Lan ra hiệu dừng.", False),
        *[(f"Ông Hải {cue}.", True) for cue in ("giơ tay ra hiệu cho Lan bấm dừng", "ra dấu tay dừng", "dứt tiếng đàn và ra dấu tay ra hiệu dừng")],
        ("Ông Hải đưa tay chỉ vào màn hình để ra hiệu đã xong.", True), (POINT, False),
        ("Ông Hải đưa tay chỉ vào màn hình để ra hiệu chưa xong.", False),
        ("Ông Hải ra dấu tay.", False), ("Ông Hải ra dấu tay chờ Lan ra hiệu dừng.", False), ("Lan ra dấu tay ra hiệu dừng.", False),
    ])
    @pytest.mark.parametrize("sound,rule", [(SOUND, "đánh đàn"), ("Ông Hải mở miệng cất tiếng hát.", "hát")])
    def test_the_gesture_has_to_signal_the_stop(self, signal, ok, sound, rule):
        cut = "Lan bấm dừng theo dấu tay của ông."
        ctx = source("Lan tập đàn.", RULE + f" Ông {rule} một lần. Cảnh kết khi " + cut)
        rows = [scene(QUESTION), scene(f"{NOD} {BEGIN} {sound} {signal} {cut}")]
        assert (outline_cut_problem(ctx, rows) is None) is ok

    @pytest.mark.parametrize("cue", ["gõ nhẹ lên bàn để ra hiệu cho Lan bắt nhịp.", "đưa tay chạm mép màn hình.", "chạm vào góc điện thoại."])
    def test_a_generated_turn_cannot_change_the_authors_signal_at_the_plan_stage(self, project_client, monkeypatch, cue):
        client, provider = project_client
        instrument(provider, monkeypatch, "Ông Hải " + cue)
        _, project = create(client, ["Đúng ba cảnh.", LOCKS[1],
            RULE + " Ông đánh đàn một lần. Cảnh kết khi Lan bấm dừng theo dấu tay của ông.",
            "Cảnh ba, hai cha con đọc. Cảnh kết khi Lan tắt đèn."])
        middle = parts(develop_project(client, project))["Middle"]
        assert cue not in middle and middle.count("bấm dừng") == 1
        assert middle.index("đánh đàn") < middle.index("ra hiệu dừng") < middle.index("bấm dừng")


    @pytest.mark.parametrize("text,ok", [
        (f"{FINISHED} {POINT}", True), (f"{FINISHED} Ông Hải giơ tay ra hiệu dừng.", True),
        (POINT, False), (FINISHED, False), (f"{FINISHED} Lan đưa tay chỉ vào màn hình.", False),
        (f"{FINISHED} {POINT.replace('màn hình', 'màn hình để bắt đầu')}", False),
        (f"{FINISHED} {FINISHED} {POINT}", False), (f"{FINISHED} {SOUND} {POINT}", False),
        (f"{SOUND} Ông Hải giơ tay ra hiệu dừng.", False), (f"Ông Hải đánh đàn lần nữa. {POINT}", False),
        (f"Ông Hải định đánh đàn xong. {POINT}", False), (f"{POINT} {FINISHED}", False),
    ])
    def test_completed_phrase_does_not_authorize_another_performance(self, text, ok):
        cut = "Lan bấm dừng theo dấu tay của ông."
        ctx = source("Lan tập đàn.", RULE + " Ông đánh đàn một lần. Cảnh kết khi " + cut)
        row = scene(f"{NOD} {BEGIN} {SOUND} {text} {cut}")
        assert (outline_cut_problem(ctx, [scene(QUESTION), row], target=2) is None) is ok

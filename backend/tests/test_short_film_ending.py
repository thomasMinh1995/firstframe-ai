import json
from uuid import uuid4

import pytest

from app.api.routes import projects
from app.application.ai_provider import StructuredResult
from test_projects import project_client  # noqa: F401
from test_screenplay_writing import writing  # noqa: F401


FINAL = "Mấy giờ con đi?"
OPENING = ["Mai ép nắp va-li xuống.", "Mai kéo khóa hai lần, mép vải vẫn kẹt.", "Mai dừng tay."]
ENDING = [
    "Ông Phúc ngồi xuống cạnh Mai.",
    "Ông Phúc gỡ nếp vải khỏi răng khóa.",
    "Ông Phúc chà mẩu nến lên răng khóa.",
    "Mai giữ nắp để ông Phúc kéo khóa qua chỗ mắc.",
    "Va-li vẫn ở phía trong ngưỡng cửa.",
]


@pytest.mark.parametrize(("index", "bad_detail"), [(0, ""), (1, ""), (0, "Mai dừng tay rồi kéo tiếp."),
                                                     (1, "Mai gật đầu rồi đáp: “Sáng mai.”")])
def test_writer_expands_saved_beats_and_preserves_the_cut(writing, monkeypatch, index, bad_detail):
    client, provider, project, _ = writing
    url = f"/api/projects/{project['id']}"

    def set_source(raw):
        outline = raw["screenplay"]["source_outline"]
        outline["source"]["context"]["constraints"] = [
            "Phim 2–3 phút. Cảnh một dừng khi Mai dừng tay.",
            f'Câu cuối “{FINAL}”. Cắt ngay sau câu này. Mai chưa trả lời.',
        ]
        outline["scenes"][0].update(characters="Mai", action=" ".join(OPENING))
        outline["scenes"][1].update(characters="Mai, Ông Phúc", action=" ".join(ENDING) +
                                    f' Ông Phúc hỏi: “{FINAL}”.')
        if index:
            raw["screenplay"]["scenes"][0]["blocks"] = [{
                "id": str(uuid4()), "kind": "action", "speaker": "",
                "text": "Mai hạ mắt về chỗ hai tay đang làm việc. Mai dừng tay.",
            }]

    projects.get_project_store().update(project["id"], set_source)
    project = client.get(url).json()

    def generate(request):
        provider.requests.append(request)
        data = json.loads(request.input_text)
        if "approved_beats" not in data:
            return StructuredResult(output=provider.output, model="writer")
        details = ["look", "look", "breath"] if not index else ["look", "steady", "wrist", "effort", "breath"]
        if bad_detail:
            details[0] = bad_detail
        return StructuredResult(output=request.response_model.model_construct(details=details), model="writer")

    monkeypatch.setattr(provider, "request_structured", generate)
    response = client.post(url + "/screenplay-proposals", json={
        "revision": project["revision"], "request_id": str(uuid4()),
        "target_scene_id": project["screenplay"]["scenes"][index]["id"],
    })
    sent = json.loads(provider.requests[0].input_text)
    anchors = ENDING if index else OPENING
    assert [beat["action"] for beat in sent["approved_beats"]] == anchors
    assert FINAL not in provider.requests[0].input_text
    if not index:
        assert "Ông Phúc gỡ nếp vải" not in provider.requests[0].input_text
    assert client.get(url).json()["screenplay"] == project["screenplay"]
    assert response.status_code == (502 if bad_detail else 200), response.text[:400]
    if not bad_detail:
        blocks = response.json()["screenplay_proposals"][-1]["scene"]["blocks"]
        assert len(blocks) == len(anchors) + index
        assert all(block["text"].endswith(anchor) for block, anchor in zip(blocks, anchors))
        assert sum(block["text"] != anchor for block, anchor in zip(blocks, anchors)) >= len(anchors) - 1
        assert "dồn lực từ cẳng tay" not in blocks[len(anchors) - 1]["text"]
        if index:
            assert (blocks[-1]["kind"], blocks[-1]["speaker"], blocks[-1]["text"]) == ("dialogue", "Ông Phúc", FINAL)
            assert "hạ mắt về chỗ hai tay" not in blocks[0]["text"]
        else:
            assert blocks[-1]["text"].endswith("Mai dừng tay.")


@pytest.mark.parametrize("mode", ["exchange", "silence", "invalid_position", "rewind", "vague", "noisy"])
def test_writer_adds_contextual_dialogue_only_between_saved_beats(writing, monkeypatch, mode):
    client, provider, project, _ = writing
    url = f"/api/projects/{project['id']}"

    def set_source(raw):
        outline = raw["screenplay"]["source_outline"]
        outline["source"]["context"]["constraints"] = [
            "Phim 2–3 phút. Cảnh một dừng khi Mai dừng tay.",
            f'Câu cuối “{FINAL}”. Cắt ngay sau câu này. Mai chưa trả lời.',
            "Mai gọi ông Phúc là ba.",
        ]
        if mode == "silence":
            outline["scenes"][1]["keep_or_avoid"] = "Không có lời thoại ngoài câu đã chốt."
        outline["scenes"][1].update(characters="Mai, Ông Phúc", action=" ".join(ENDING) +
                                    f' Ông Phúc hỏi: “{FINAL}”.')

    projects.get_project_store().update(project["id"], set_source)
    project = client.get(url).json()

    def generate(request):
        provider.requests.append(request)
        dialogue = [
            {"speaker": "Mai", "after_action": 3, "text": "Con giữ đầu này nhé, ba."},
            {"speaker": "Ông Phúc", "after_action": 3, "text": "Ừ, thấp xuống chút."},
        ]
        if mode == "silence":
            dialogue = []
        if mode == "invalid_position":
            dialogue[0]["after_action"] = len(ENDING)
        if mode == "rewind":
            dialogue.append({"speaker": "Ông Phúc", "after_action": 3, "text": "Để ba gỡ nếp vải trước."})
        if mode == "vague":
            dialogue = [{"speaker": "Ông Phúc", "after_action": 3, "text": "Con ơi, ba giúp."}]
        if mode == "noisy":
            assert request.response_model.model_json_schema()["properties"]["dialogue"]["maxItems"] == 5
            dialogue.extend({"speaker": "Ông Phúc", "after_action": 3, "text": text}
                            for text in ("Để con kéo.", "Con yên lặng nhé.", "Để con đặt."))
        return StructuredResult(
            output=request.response_model.model_construct(
                details=["approach", "steady", "wrist", "effort", "breath"], dialogue=dialogue),
            model="writer",
        )

    monkeypatch.setattr(provider, "request_structured", generate)
    response = client.post(url + "/screenplay-proposals", json={
        "revision": project["revision"], "request_id": str(uuid4()),
        "target_scene_id": project["screenplay"]["scenes"][1]["id"],
    })
    assert client.get(url).json()["screenplay"] == project["screenplay"]
    assert response.status_code == (502 if mode == "invalid_position" else 200), response.text[:400]
    if mode == "invalid_position":
        return
    blocks = response.json()["screenplay_proposals"][-1]["scene"]["blocks"]
    assert all(block["text"].endswith(anchor) for block, anchor in
               zip([b for b in blocks if b["kind"] == "action"], ENDING, strict=True))
    assert (blocks[-1]["kind"], blocks[-1]["speaker"], blocks[-1]["text"]) == ("dialogue", "Ông Phúc", FINAL)
    expected = [] if mode == "silence" else [("Mai", "Con giữ đầu này nhé, ba."), ("Ông Phúc", "Ừ, thấp xuống chút.")]
    if mode == "vague":
        expected = [("Mai", "Con giữ nắp nhé.")]
    assert [(b["speaker"], b["text"]) for b in blocks[:-1] if b["kind"] == "dialogue"] == expected
    if mode == "exchange":
        assert blocks[2]["text"].endswith(ENDING[2])
        assert blocks[5]["text"].endswith(ENDING[3])


@pytest.mark.parametrize("index", [0, 1])
def test_writer_respects_a_saved_cut_and_spoken_beats_with_large_previous_scene(writing, monkeypatch, index):
    client, provider, project, _ = writing
    url = f"/api/projects/{project['id']}"
    cuts = ["Bình đặt máy xuống bàn.", "Âm thanh đầu tiên vang lên."]

    def set_source(raw):
        script = raw["screenplay"]
        outline = script["source_outline"]
        outline["source"]["context"]["constraints"] = [
            "Phim 2–3 phút. Bình gọi bà Sáu là mẹ.",
            "Cảnh một kết khi Bình đặt máy xuống bàn.",
            "Cắt ở tiếng đầu tiên.",
        ]
        for scene, beats in zip(outline["scenes"], [
            f"Bình đem máy vào phòng. Bình đề nghị mẹ cho nghe bản nhạc. {cuts[0]}",
            f"Bà Sáu đồng ý. Bình bấm phát. {cuts[1]}",
        ], strict=True):
            scene.update(characters="Bình, Bà Sáu", action=beats)
            outline["provenance"][f"m2:{scene['id']}:action"] = {"origin": "author_input"}
        if index:
            script["scenes"][0]["blocks"] = [
                {"id": str(uuid4()), "kind": "action", "text": "Nhịp trước. " * 500},
                {"id": str(uuid4()), "kind": "action", "text": "Bình đặt máy xuống bàn."},
            ]

    projects.get_project_store().update(project["id"], set_source)
    project = client.get(url).json()

    def generate(request):
        assert "approved_beats" in json.loads(request.input_text)
        assert "Nhịp trước." not in request.input_text
        return StructuredResult(output=request.response_model.model_construct(details=["look"] * 3), model="writer")

    monkeypatch.setattr(provider, "request_structured", generate)
    response = client.post(url + "/screenplay-proposals", json={
        "revision": project["revision"], "request_id": str(uuid4()),
        "target_scene_id": project["screenplay"]["scenes"][index]["id"],
    })
    assert response.status_code == 200, response.text[:400]
    blocks = response.json()["screenplay_proposals"][-1]["scene"]["blocks"]
    spoken = blocks[0 if index else 1]
    assert (spoken["kind"], spoken["speaker"]) == ("dialogue", "Bà Sáu" if index else "Bình")
    assert blocks[-1]["kind"] == "action" and blocks[-1]["text"].endswith(cuts[index])


@pytest.mark.parametrize("index", [0, 1])
def test_writer_keeps_timed_action_stops_when_brief_has_no_locked_quote(writing, monkeypatch, index):
    client, provider, project, _ = writing
    url = f"/api/projects/{project['id']}"
    actions = [
        ["Vy nhấc lồng bàn.", "Vy thấy hai bát.", "Vy đặt lồng bàn xuống cạnh mâm."],
        ["Bà Thu đẩy bát canh về Vy.", "Vy chia canh vào hai bát.", "Vy buông tay khỏi bát đặt trước mẹ."],
    ]

    def set_source(raw):
        outline = raw["screenplay"]["source_outline"]
        outline["source"]["context"]["constraints"] = [
            "Phim 2–3 phút. Cảnh một chỉ có Vy và dừng khi Vy đặt lồng bàn cạnh mâm.",
            "Dừng khi Vy buông tay khỏi bát canh đã đặt trước mẹ.",
            "Không có lời thoại.",
        ]
        for scene, cast, beats in zip(outline["scenes"], ["Vy", "Vy, Bà Thu"], actions, strict=True):
            scene.update(characters=cast, action=" ".join(beats))
            outline["provenance"][f"m2:{scene['id']}:action"] = {"origin": "author_input"}

    projects.get_project_store().update(project["id"], set_source)
    project = client.get(url).json()

    def generate(request):
        provider.requests.append(request)
        return StructuredResult(output=request.response_model.model_construct(details=["look", "wrist", "breath"]),
                                model="writer")

    monkeypatch.setattr(provider, "request_structured", generate)
    response = client.post(url + "/screenplay-proposals", json={
        "revision": project["revision"], "request_id": str(uuid4()),
        "target_scene_id": project["screenplay"]["scenes"][index]["id"],
    })
    assert "approved_beats" in json.loads(provider.requests[0].input_text)
    assert response.status_code == 200, response.text[:400]
    blocks = response.json()["screenplay_proposals"][-1]["scene"]["blocks"]
    assert all(block["kind"] == "action" and block["text"].endswith(beat)
               for block, beat in zip(blocks, actions[index], strict=True))


@pytest.mark.parametrize("exchange", ["valid", "missing", "wrong_voice"])
def test_writer_realizes_approved_coordination_before_moving_the_prop(writing, monkeypatch, exchange):
    client, provider, project, _ = writing
    url = f"/api/projects/{project['id']}"
    actions = [
        "Ông Bình ngồi xuống cạnh Hà.",
        "Hai người thống nhất bằng lời cách nhấc chậu.",
        "Hà và ông Bình nhấc chậu vào hiên.",
        "Hai người buông tay.",
    ]

    def set_source(raw):
        outline = raw["screenplay"]["source_outline"]
        outline["source"]["context"]["constraints"] = [
            "Phim 2–3 phút.", "Dừng khi hai người buông tay.", "Hà gọi ông Bình là bố.",
        ]
        source = outline["scenes"][1]
        source.update(characters="Hà, Ông Bình", action=" ".join(actions))
        outline["provenance"][f"m2:{source['id']}:action"] = {"origin": "author_input"}

    projects.get_project_store().update(project["id"], set_source)
    project = client.get(url).json()

    def generate(request):
        provider.requests.append(request)
        dialogue = [
            {"speaker": "Hà", "after_action": 1, "text": "Bố, đợi con đếm rồi nhấc nhé."},
            {"speaker": "Ông Bình", "after_action": 1, "text": "Ừ, bố chờ con."},
        ] if exchange != "missing" else []
        if exchange == "wrong_voice":
            dialogue[0]["text"] = "Bố, em đếm rồi mình nhấc nhé."
        return StructuredResult(output=request.response_model.model_construct(
            details=["approach", "look", "steady", "rest"], dialogue=dialogue), model="writer")

    monkeypatch.setattr(provider, "request_structured", generate)
    response = client.post(url + "/screenplay-proposals", json={
        "revision": project["revision"], "request_id": str(uuid4()),
        "target_scene_id": project["screenplay"]["scenes"][1]["id"],
    })
    assert response.status_code == (200 if exchange == "valid" else 502), response.text[:400]
    if exchange == "valid":
        blocks = response.json()["screenplay_proposals"][-1]["scene"]["blocks"]
        assert [b["kind"] for b in blocks] == ["action", "dialogue", "dialogue", "action", "action"]
        assert [b["speaker"] for b in blocks[1:3]] == ["Hà", "Ông Bình"]
        assert [b["text"].endswith(expected) for b, expected in zip(
            [blocks[0], blocks[3], blocks[4]], [actions[0], actions[2], actions[3]], strict=True)] == [True] * 3


def test_writer_preserves_the_approved_audible_cut_from_an_ai_outline(writing, monkeypatch):
    client, provider, project, _ = writing
    url = f"/api/projects/{project['id']}"
    cut = "Tiếng nhạc đầu tiên vang lên."
    beats = ["Mai đặt máy phát trước mặt ông Phúc.", "Ông Phúc bấm phát.", cut]

    def set_source(raw):
        outline = raw["screenplay"]["source_outline"]
        outline["source"]["context"]["constraints"] = ["Phim 2–3 phút.", "Cắt khi tiếng nhạc đầu tiên vang lên."]
        scene = outline["scenes"][-1]
        scene.update(characters="Mai, Ông Phúc", action=" ".join(beats))
        outline["provenance"] = {f"m2:{scene['id']}:action": {"origin": "ai_proposal"}}

    projects.get_project_store().update(project["id"], set_source)
    project = client.get(url).json()

    def generate(request):
        provider.requests.append(request)
        if "approved_beats" not in json.loads(request.input_text):
            return StructuredResult(output=provider.output, model="writer")
        return StructuredResult(output=request.response_model(details=["look", "steady", "ease"]), model="writer")

    monkeypatch.setattr(provider, "request_structured", generate)
    response = client.post(url + "/screenplay-proposals", json={
        "revision": project["revision"], "request_id": str(uuid4()),
        "target_scene_id": project["screenplay"]["scenes"][-1]["id"],
    })
    assert response.status_code == 200
    data = json.loads(provider.requests[0].input_text)
    assert [beat["action"] for beat in data["approved_beats"]] == beats
    assert "story_plan" not in data
    output = response.json()["screenplay_proposals"][-1]["scene"]["blocks"]
    assert [block["kind"] for block in output] == ["action"] * len(beats)
    assert output[-1]["text"] == cut

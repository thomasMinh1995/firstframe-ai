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

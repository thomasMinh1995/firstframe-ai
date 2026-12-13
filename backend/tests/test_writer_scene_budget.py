import json
from uuid import uuid4

import pytest

from app.api.routes import screenplays as routes
from app.application.ai_provider import ProviderMetadata, strict_json_instructions
from test_projects import project_client  # noqa: F401
from test_screenplay_writing import writing  # noqa: F401


@pytest.mark.parametrize("backend", ["ollama", "gemini"])
@pytest.mark.parametrize("essential_too_large", [False, True])
def test_long_previous_scenes_keep_context_for_target_cut(writing, essential_too_large, backend):
    client, provider, project, _ = writing
    provider.metadata = ProviderMetadata(backend, "test-writer", {"num_ctx": 16384} if backend == "ollama" else {"max_output_tokens": 4096})
    url = f"/api/projects/{project['id']}"
    target_id = str(uuid4())
    target_source_id = str(uuid4())
    cut = "Tiếng đầu của đoạn ghi âm vang lên."
    entry = "Đoạn ghi âm nằm trong máy, chưa phát lại."
    condition = "Cha tự bấm phát. Cắt ở âm đầu, giữ khoảng lặng sau khi thu."
    padding = "Một cử chỉ ở nhịp chuẩn bị. " * 140

    def add_context(raw):
        script = raw["screenplay"]
        outline = script["source_outline"]
        outline["source"]["context"]["constraints"] = [condition]
        outline["provenance"] = {f"m2:{scene['id']}:action": {"origin": "ai_proposal"}
                                 for scene in outline["scenes"]}
        for source, saved in zip(outline["scenes"], script["scenes"], strict=True):
            source["action"] = padding
            saved["blocks"] = [{"id": str(uuid4()), "kind": "action", "speaker": "", "text": padding}]
        script["scenes"][-1]["blocks"].append(
            {"id": str(uuid4()), "kind": "action", "speaker": "", "text": entry})
        outline["scenes"].append({"id": target_source_id, "title": "Nghe lại",
                                  "action": (padding * 2 if essential_too_large else "") + cut})
        script["scenes"].append({"id": target_id, "source_scene_id": target_source_id,
                                 "heading": "Nghe lại", "blocks": []})

    routes.projects.get_project_store().update(project["id"], add_context)
    before = client.get(url).json()
    response = client.post(url + "/screenplay-proposals", json={
        "revision": before["revision"], "request_id": str(uuid4()), "target_scene_id": target_id,
    })
    if essential_too_large:
        assert response.status_code == 422
        assert provider.requests == []
    else:
        assert response.status_code == 200, response.text
        request, = provider.requests
        sent = json.loads(request.input_text)
        assert condition in sent["author_intent"]["constraints"]
        assert sent["source_scene"]["action"] == cut
        assert entry in request.input_text and padding not in request.input_text
        measured = len(request.input_text.encode()) + len(strict_json_instructions(request).encode())
        metadata = response.json()["screenplay_proposals"][-1]["parameters"]
        if backend == "ollama":
            assert measured == metadata["request_bytes"] <= metadata["request_budget_bytes"] == 11776
        else:
            assert measured < metadata["request_bytes"] <= metadata["request_budget_bytes"] == 12000
        assert metadata["original_request_bytes"] > metadata["request_budget_bytes"]
        assert metadata["context_compacted"]
    assert client.get(url).json()["screenplay"] == before["screenplay"]

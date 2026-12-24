"""Compare both UI preferences on a complete HTTP/NDJSON pipeline using an isolated fake."""
import json
import re
import socket
from uuid import uuid4

import pytest
from test_draft_runs import complete, drafting
from test_projects import payload, project_client
from test_screenplay_pdf import exported
from test_screenplay_selection import select
from test_screenplay_writing import WritingProvider

from app.api.routes import projects, screenplays, screenplay_reviews
from app.api.schemas.projects import ProjectResponse
from app.application.draft_run_store import source_key

CASES = [
    (text, choice, src if choice == "auto" else choice)
    for text, src in [("Người cha chờ con gái về trong căn bếp.", "vi"),
                      ("A father is waiting for his daughter in the kitchen.", "en")]
    for choice in ("auto", "vi", "en")
] + [(text, "auto", None) for text in ("AI", "Mẹ muốn về. She waits for her son.")]


def canonical(data):
    # Preserve equality relationships between repeated references.
    ids = {}
    def replace(match):
        return ids.setdefault(match[0], f"id{len(ids)}")
    data = re.sub(r"\d{4}-\d\d-\d\dT\d\d:\d\d:\d\d\.\d+\+00:00", "<time>", json.dumps(data))
    encoded = re.sub(r"[0-9a-f]{8}-(?:[0-9a-f]{4}-){3}[0-9a-f]{12}", replace, data)
    return json.dumps(json.loads(encoded), sort_keys=True)


def record(provider, transcript, target):
    original = provider.request_structured

    def request(req):
        transcript.append([req.stage, req.instructions, req.input_text, req.response_model.model_json_schema()])
        language = {"vi": "Vietnamese", "en": "English"}[target]
        if req.stage in ("reasoning", "planning", "evaluation"):
            assert f"Target response language: {language}" in req.input_text
        else:
            assert json.loads(req.input_text)["response_language"] == language
        if req.response_model.__name__ == "QwenSceneComposition":
            from app.application.ai_provider import StructuredResult
            provider.requests.append(req)
            fields = req.response_model.model_json_schema()["properties"]
            line = "The father waits in the kitchen." if target == "en" else "Người cha vẫn chờ con trong bếp."
            output = req.response_model(heading=fields["heading"]["const"], dialogue=[],
                                        translations=[line] * fields["translations"]["minItems"])
            return StructuredResult(output=output, model=provider.metadata.model)
        result = original(req)
        value = result.output
        if target == "vi" and req.stage == "reasoning":
            value.summary = "Người cha vẫn chờ con gái trong bếp."
            value.notes = []
            value.ai_suggestions = ["Để người cha đứng bên cửa bếp."]
            value.missing_information = ["Con gái chờ điều gì?"]
        if target == "vi" and req.stage == "planning":
            def localize(node):
                if isinstance(node, dict):
                    return {k: localize(v) for k, v in node.items()}
                if isinstance(node, list):
                    return [localize(v) for v in node]
                return "Người cha vẫn chờ con gái." if isinstance(node, str) else node
            value.story_plan = type(value.story_plan).model_validate(localize(value.story_plan.model_dump()))
        if target == "vi" and req.stage == "evaluation":
            for item in value.reviews:
                item.observation = "Chi tiết này vẫn giữ đúng lựa chọn của tác giả."
            for item in value.decision_checks:
                item.draft_reason = "Người cha vẫn chờ con gái trong bếp."
                item.suggestion_reason = "Không có đề nghị sửa."
        if req.stage == "scene_generation" and target == "en":
            for i, scene in enumerate(value.scenes):
                scene.title, scene.action = f"Kitchen {i}", "The father waits in the kitchen."
                scene.purpose, scene.transition = "Keep the pause.", "Cut to the door."
        if req.stage == "screenplay_generation" and target == "en":
            value.scene.heading = "INT. KITCHEN"
            value.scene.blocks[0].text = "The father watches the door."
            value.scene.blocks[1].speaker, value.scene.blocks[1].text = "Daughter", "I am here, Dad."
        return result

    provider.request_structured = request


@pytest.mark.parametrize("trial", [False, True, "qwen2.5:3b", "qwen2.5:7b"], ids=["default", "trial", "3b", "7b"])
@pytest.mark.parametrize(("idea", "choice", "expected"), CASES)
@pytest.mark.parametrize("automatic", [False, True], ids=["manual", "draft"])
def test_ui_pair_leaves_commands_sources_and_pdf_identical(drafting, monkeypatch, idea, choice, expected, automatic, trial):
    def forbid_network(*args, **kwargs):
        pytest.fail("The writing matrix must run without network access")

    monkeypatch.setattr(socket.socket, "connect", forbid_network)
    monkeypatch.setattr(socket.socket, "connect_ex", forbid_network)
    monkeypatch.setattr(socket, "getaddrinfo", forbid_network)
    monkeypatch.setenv("FIRSTFRAME_BILINGUAL_AI", "true" if trial else "false")
    client, providers = drafting
    if isinstance(trial, str):
        from test_qwen_release_matrix import enable
        enable(monkeypatch, providers, trial)
    providers[1].count = 1
    trace = []
    target = expected or "en"
    for provider in providers:
        record(provider, trace, target)
    for module, name, provider in [(projects, "get_scene_provider", providers[1]),
                                   (screenplays, "get_screenplay_provider", providers[2]),
                                   (screenplay_reviews, "get_review_provider", providers[3])]:
        monkeypatch.setattr(module, name, lambda selected=provider: selected)

    def attempt(ui):
        trace.clear()
        client.cookies.set("ff_ui_language", ui)
        client.headers["accept-language"] = ui
        p = client.post("/api/projects").json()
        base = "/api/projects/" + p["id"]

        def edit(**changes):
            response = client.put(base, json={**payload(p), "response_language": p["response_language"], **changes})
            assert response.status_code == 200, response.text
            return response.json()

        def post(path, stream=False, **values):
            suffix = "/stream?checkpoints=true" if stream else ""
            result = client.post(base + "/" + path + suffix, json=dict(revision=p["revision"], **values))
            assert result.status_code == 200, result.text
            if not stream:
                return result.json()
            events = [json.loads(x) for x in result.text.splitlines() if x]
            assert events[-1]["type"] == "result", events[-1]
            if path == "plan":
                saved = next(e["project"] for e in events if e["type"] == "checkpoint")
                assert saved["plan_generations"][-1]["target_language"] == target
            return events[-1]["project"]

        p = edit(idea=idea, response_language=choice)
        assert p["writing_targets"]["project"] == expected
        if expected is None:
            for path in (["draft-runs"] if automatic else ["analyze", "clarify"]):
                body = {"revision": p["revision"]}
                if automatic:
                    body["request_id"] = str(uuid4())
                assert client.post(base + "/" + path, json=body).status_code == 422
            assert not trace and client.get(base).json() == p
            p = edit(response_language=target)
        original_key = source_key(ProjectResponse.model_validate(p))
        if automatic:
            rid = str(uuid4())
            path = "draft-runs/" + rid
            info = post("draft-runs", request_id=rid)
            assert info["target_language"] == target
            ready, candidate = complete(client, base + "/" + path)
            assert ready["target_language"] == target
            assert client.get(base).json() == p
            p = post(path + "/adopt", candidate_revision=candidate["revision"])
        else:
            p = post("analyze")
            p = post("clarify", stream=True)
            p = post("plan", stream=True)
            assert p["feedback_is_current"]
            p = post("scene-outline")
            p = post("scene-suggestions", stream=True, request_id=str(uuid4()), mode="list")
            suggestion = p["scene_proposals"][-1]
            assert suggestion["id"] in p["applicable_scene_proposal_ids"]
            outline = p["scene_outline"]
            p = edit(scene_outline=dict(id=outline["id"], version=outline["version"], scenes=suggestion["scenes"]),
                     scene_proposal_id=suggestion["id"])
            p = post("screenplay", request_id=str(uuid4()))
            scene = p["screenplay"]["scenes"][0]["id"]
            rid = str(uuid4())
            before = p["screenplay"]
            p = post("screenplay-proposals", stream=True, request_id=rid, target_scene_id=scene)
            assert p["screenplay"] == before and rid in p["applicable_screenplay_proposal_ids"]
            p = post(f"screenplay-proposals/{rid}/apply")
            p = post("screenplay-reviews", stream=True, request_id=str(uuid4()), target_scene_id=scene)
        assert p["screenplay"]["writing_language"] == target
        assert p["screenplay"]["source_outline"]["source"]["context"]["idea"] == idea
        assert p["current_screenplay_review_ids"]
        count = len(trace)
        assert {s[0] for s in trace} >= {"reasoning", "planning", "evaluation", "scene_generation",
                                         "screenplay_generation", "screenplay_review"}
        saved, _ = select(client, p)
        assert saved.status_code == 200, saved.text
        chosen = saved.json()
        assert chosen["screenplay_handoff"]["document_language"] == target
        pdf = exported(client, chosen)
        assert pdf.status_code == 200
        client.cookies.set("ff_ui_language", "en" if ui == "vi" else "vi")
        assert client.get(base).json() == chosen
        assert exported(client, chosen).content == pdf.content
        assert count == len(trace)

        # Changing the writing choice after an export must use the saved command
        # even when the outline was created in the opposite language.
        switched = "vi" if target == "en" else "en"
        frozen = chosen["screenplay_handoff"]
        p = chosen
        p = edit(response_language=switched)
        assert p["screenplay"] == frozen["screenplay"]
        assert p["writing_targets"]["screenplay"] == switched
        with monkeypatch.context() as patch:
            writer = WritingProvider()
            if isinstance(trial, str):
                enable(patch, [writer], trial)
            record(writer, trace, switched)
            patch.setattr(screenplays, "get_screenplay_provider", lambda: writer)
            rid = str(uuid4())
            p = post("screenplay-proposals", stream=True, request_id=rid,
                     target_scene_id=p["screenplay"]["scenes"][0]["id"])
            proposal = p["screenplay_proposals"][-1]
            assert proposal["target_language"] == switched
            assert p["screenplay"] == proposal["source_screenplay"] == frozen["screenplay"]
            assert rid in p["applicable_screenplay_proposal_ids"]
            p = post(f"screenplay-proposals/{rid}/apply")
            assert len(writer.requests) == 1
        assert p["screenplay"]["writing_language"] == switched
        assert p["screenplay"]["source_outline"] == frozen["screenplay"]["source_outline"]
        assert p["screenplay_handoff"] == frozen
        assert exported(client, p, frozen["id"]).content == pdf.content
        updated = select(client, p)[0].json()
        assert updated["screenplay_handoff"]["document_language"] == switched
        new_pdf = exported(client, updated)
        assert new_pdf.status_code == 200 and new_pdf.content != pdf.content
        assert len(trace) == count + 1
        return (original_key, canonical([trace, chosen["screenplay"], chosen["current_screenplay_review_ids"],
                                        updated["screenplay_selections"]]), pdf.content, new_pdf.content)

    assert attempt("vi") == attempt("en")

"""Draft Worker may request a correction, never a second charge for an uncertain result."""
import json
from io import BytesIO
from uuid import uuid4

import pytest
from pypdf import PdfReader
from test_draft_runs import drafting  # noqa: F401
from test_outline_action_sequence import SALE, VALID, WAIT
from test_projects import payload, project_client  # noqa: F401
from test_screenplay_pdf import exported
from test_screenplay_selection import select
from test_writer_action_sequence import DONE, cinema_brief, output

from app.api.routes import draft_runs as api
from app.application.ai_provider import (
    MalformedProviderResponseError, ProviderMetadata, ProviderRateLimitError, ProviderTimeoutError,
    ProviderUnavailableError, StructuredResult,
)
from app.application.draft_run_store import DraftRunStore

BAD = [DONE[0], DONE[1], DONE[2], "Ba ngồi bên con. Ánh sáng máy chiếu soi gương mặt hai người."]


def setup_run(drafting, monkeypatch, *, limit=16, hook=None, repeat=False, early=False, initial=None, second=VALID, **options):
    client, providers = drafting
    url, project = cinema_brief(client)
    key = str(uuid4())
    run = url + "/draft-runs/" + key
    writer = providers[2]
    writer.metadata = ProviderMetadata("gemini", "fixture", {
        "max_calls": limit, "run_output_tokens": limit * 4096, "max_output_tokens": 4096,
    })

    def outline(request):
        providers[1].requests.append(request)
        return StructuredResult(request.response_model(scenes=[
            dict(title="Quầy vé", location="Quầy vé", action=SALE, characters="Linh, Ba"),
            dict(title="Khán phòng", location="Khán phòng", action=second + " Màn ảnh sáng lên.",
                 characters="Linh, Ba"),
        ]), "scenes")

    def generate(request):
        writer.requests.append(request)
        data = json.loads(request.input_text)
        if data["scene_position"]["number"] == 1:
            lines = [SALE, DONE[2]] if early and "scene_repair" not in data else [SALE]
            return StructuredResult(output(lines, "Quầy vé"), "writer")
        repair = data.get("scene_repair")
        if hook:
            hook(client, url, run, repair)
        return StructuredResult(output(DONE if repair and not repeat else (initial or BAD), "Khán phòng"), "writer")

    monkeypatch.setattr(providers[1], "request_structured", outline)
    monkeypatch.setattr(writer, "request_structured", generate)
    assert client.post(url + "/draft-runs", json={"revision": project["revision"], "request_id": key, **options}).is_success
    return client, run, writer.requests


def resume(client, run):
    return client.post(run + "/continue", json={"candidate_revision": client.get(run).json()["candidate_revision"]})


def snapshot(client, run):
    status = client.get(run).json()
    scenes = client.get(run + "/candidate").json()["project"]["screenplay"]["scenes"]
    assert [b["text"] for b in scenes[0]["blocks"]] == [SALE]
    return status, [b["text"] for b in scenes[1]["blocks"]]


def test_automatic_correction_preserves_first_scene_and_selected_pdf(drafting, monkeypatch):
    client, run, calls = setup_run(drafting, monkeypatch)
    assert resume(client, run).is_success
    status, lines = snapshot(client, run)
    assert status["status"] == "ready" and lines == DONE
    reviews = client.get(run + "/candidate").json()["project"]["screenplay_reviews"]
    assert len(calls) == 3 and [r["status"] for r in reviews] == ["ready", "ready"]
    assert json.loads(calls[2].input_text)["scene_repair"]["code"] == "closing_cue"
    url = run.split("/draft-runs/")[0]
    before = client.get(url).json()
    assert before["screenplay"] is None
    saved = client.post(run + "/adopt", json={"candidate_revision": status["candidate_revision"],
                                               "revision": before["revision"]}).json()
    frozen = select(client, saved)[0].json()
    doc = PdfReader(BytesIO(exported(client, frozen).content))
    text = " ".join(" ".join(p.extract_text() for p in doc.pages).split())
    assert SALE in text and DONE[-1] in text and BAD[-1] not in text
    assert len(calls) == 3


@pytest.mark.parametrize("limit,expected", [(6, 2), (16, 3)])
def test_budget_and_failed_correction_stop_without_losing_progress(drafting, monkeypatch, limit, expected):
    client, run, calls = setup_run(drafting, monkeypatch, repeat=True, limit=limit)
    assert resume(client, run).is_success
    status, lines = snapshot(client, run)
    assert not lines and status["status"] == "partial" and status["completed_scenes"] == 1
    assert len(calls) == expected
    resume(client, run)
    assert not snapshot(client, run)[1] and len(calls) == expected


@pytest.mark.parametrize("when", ["first", "repair"])
@pytest.mark.parametrize("action", ["cancel", "changed"])
def test_source_and_cancellation_guard_both_send_and_apply(drafting, monkeypatch, when, action):
    def hook(client, url, run, repair):
        if bool(repair) == (when == "repair"):
            if action == "cancel":
                assert client.post(run + "/cancel").is_success
            else:
                p = client.get(url).json()
                assert client.put(url, json={**payload(p), "idea": "Tác giả chọn một câu chuyện khác."}).is_success

    client, run, calls = setup_run(drafting, monkeypatch, hook=hook)
    assert resume(client, run).is_success
    status, lines = snapshot(client, run)
    assert status["status"] == ("cancelled" if action == "cancel" else "partial")
    assert not lines and len(calls) == (3 if when == "repair" else 2)


@pytest.mark.parametrize("error", [ProviderTimeoutError, ProviderUnavailableError,
                                    ProviderRateLimitError, MalformedProviderResponseError])
@pytest.mark.parametrize("during_repair", [False, True])
def test_no_automatic_retry_for_service_or_shape_failures(drafting, monkeypatch, error, during_repair):
    def hook(client, url, run, repair):
        if bool(repair) == during_repair:
            raise error("failed")

    client, run, calls = setup_run(drafting, monkeypatch, hook=hook)
    assert resume(client, run).is_success
    assert not snapshot(client, run)[1]
    assert len(calls) == (3 if during_repair else 2)
    if during_repair:
        resume(client, run)
        assert len(calls) == 3


@pytest.mark.parametrize("point", ["first_received", "repair_sent", "repair_received"])
def test_recovery_reuses_durable_receipt_or_blocks_uncertainty(drafting, monkeypatch, point):
    class Crash(BaseException):
        pass

    original = DraftRunStore.change

    def change(self, project_id, run_id, fn, **kwargs):
        result = original(self, project_id, run_id, fn, **kwargs)
        calls = [c for c in result["calls"] if c["stage"] == "screenplay_generation"]
        if len(calls) == (2 if point == "first_received" else 3):
            if ("output" in calls[-1]) == (point != "repair_sent"):
                raise Crash()
        return result

    client, run, calls = setup_run(drafting, monkeypatch)
    monkeypatch.setattr(DraftRunStore, "change", change)
    with pytest.raises(Crash):
        resume(client, run)
    monkeypatch.setattr(DraftRunStore, "change", original)
    api.store().recover("restart")
    response = resume(client, run)
    if point == "repair_sent":
        assert response.status_code == 409 and len(calls) == 2
    else:
        assert response.is_success and snapshot(client, run)[1] == DONE and len(calls) == 3


def test_independent_repairs_cannot_cross_scene_boundaries(drafting, monkeypatch):
    client, run, calls = setup_run(drafting, monkeypatch, early=True)
    assert resume(client, run).is_success
    assert snapshot(client, run)[1] == DONE
    data = [json.loads(c.input_text) for c in calls]
    assert [d["scene_position"]["number"] for d in data] == [1, 1, 2, 2]
    assert [d["scene_repair"]["code"] for d in data if "scene_repair" in d] == ["wrong_scene", "closing_cue"]
    assert data[1]["scene_repair"]["scene_id"] != data[3]["scene_repair"]["scene_id"]


def test_legacy_receipt_without_scene_identity_does_not_authorize_repair(drafting, monkeypatch):
    original = DraftRunStore.change

    def change(self, project_id, run_id, fn, **kwargs):
        def legacy(r):
            fn(r)
            for call in r["calls"]:
                call.pop("writer_scene", None)
        return original(self, project_id, run_id, legacy, **kwargs)

    monkeypatch.setattr(DraftRunStore, "change", change)
    client, run, calls = setup_run(drafting, monkeypatch)
    assert resume(client, run).is_success
    assert not snapshot(client, run)[1] and len(calls) == 2


def test_only_one_continue_can_claim_the_repair(drafting, monkeypatch):
    conflicts = []

    def hook(client, url, run, repair):
        if repair:
            conflicts.append(resume(client, run).status_code)

    client, run, calls = setup_run(drafting, monkeypatch, hook=hook)
    assert resume(client, run).is_success
    assert conflicts == [409] and len(calls) == 3 and snapshot(client, run)[1] == DONE


@pytest.mark.parametrize("cue", [
    "Màn hình lớn phía trước bừng sáng.",
    "Màn ảnh rộng bắt đầu sáng lên.",
])
def test_screen_light_without_repair(drafting, monkeypatch, cue):
    lines = DONE[:-1] + ["Ba ngồi bên con.", cue]
    client, run, calls = setup_run(drafting, monkeypatch, initial=lines)
    assert resume(client, run).is_success
    assert snapshot(client, run)[1] == lines
    assert len(calls) == 2


def test_failed_repair_stops_continue_and_rechecks_legacy_output_once(drafting, monkeypatch):
    client, run, calls = setup_run(drafting, monkeypatch, repeat=True)
    assert resume(client, run).is_success
    status, lines = snapshot(client, run)
    assert status["continue_block_reason"] == "repair_unchanged"
    assert not status["can_continue"] and not lines and len(calls) == 3
    assert resume(client, run).status_code == 409

    def legacy(r):
        r.pop("repair_failure")
        r["calls"][-1]["key"] = "old-repair-prompt"

    api.store().change(status["project_id"], status["id"], legacy)
    assert resume(client, run).is_success
    assert snapshot(client, run)[0]["continue_block_reason"] == "repair_unchanged"
    assert resume(client, run).status_code == 409 and len(calls) == 3


def test_implicit_ticket_group_reaches_pdf_without_repair(drafting, monkeypatch):
    lines = [
        DONE[0], DONE[1],
        "Ba đưa hai tấm vé giấy cũ lên, bấm một lỗ tròn nhỏ trên từng tấm rồi cẩn thận đút chúng vào túi áo ngực.",
        "Ba ngồi xuống bên con đúng lúc màn ảnh bừng sáng.",
    ]
    client, run, calls = setup_run(drafting, monkeypatch, initial=lines)
    assert resume(client, run).is_success
    status, actual = snapshot(client, run)
    assert len(calls) == 2 and all("scene_repair" not in json.loads(c.input_text) for c in calls)
    assert status["status"] == "ready" and actual == lines
    url = run.split("/draft-runs/")[0]
    response = client.post(run + "/adopt", json={
        "candidate_revision": status["candidate_revision"], "revision": client.get(url).json()["revision"],
    })
    assert response.is_success
    saved = client.get(url).json()
    assert [b["text"] for b in saved["screenplay"]["scenes"][1]["blocks"]] == lines
    frozen = select(client, saved)[0].json()
    doc = PdfReader(BytesIO(exported(client, frozen).content))
    text = " ".join(" ".join(page.extract_text() for page in doc.pages).split())
    assert all(line in text for line in lines) and len(calls) == 2


def uncertain_mentor(mentor, monkeypatch):
    original = mentor.request_structured
    monkeypatch.setattr(mentor, "metadata", ProviderMetadata("gemini", "fixture"))

    def reply(request):
        result = original(request)
        if request.stage != "evaluation":
            return result
        data = result.output.model_dump()
        context = json.JSONDecoder().raw_decode(
            request.input_text.split("Card review context (JSON data):\n", 1)[1])[0]
        review, = data["reviews"]
        review.update(comparison="uncertain", observation="Chưa rõ ranh giới giữa hai cảnh.",
                      suggestion="Gộp thành hai cảnh.")
        data["passed"] = False
        for check in data["decision_checks"]:
            if check["decision_id"] == review["decision_id"]:
                other = next(c["id"] for c in context["cards"] if c["id"] != review["card_id"])
                check.update(draft_comparison="uncertain", card_ids=[review["card_id"], other])
            check.update(suggestion_comparison="uncertain", suggestion_reason="Chưa rõ tác động.")
        return StructuredResult(request.response_model.model_validate(data), result.model)

    monkeypatch.setattr(mentor, "request_structured", reply)


@pytest.mark.parametrize("action", ["Ba cầm kìm bấm hai tấm vé giấy trên tay.", "Ba dùng kìm bấm hai tấm vé."])
def test_instrument_from_outline_to_selected_pdf(drafting, monkeypatch, action):
    mentor, outline, writer, reviewer = drafting[1]
    uncertain_mentor(mentor, monkeypatch)
    second = VALID.replace("Ba bấm hai tấm vé", action[:-1])
    lines = [DONE[0], DONE[1], action, DONE[-1]]
    client, run, calls = setup_run(drafting, monkeypatch, initial=lines, second=second)
    assert resume(client, run).is_success
    state = client.get(run).json()
    assert state["status"] == "ready", state
    assert snapshot(client, run)[1] == lines
    candidate = client.get(run + "/candidate").json()
    review = candidate["plan_review"]
    assert review and review["passed"] is None
    note, = review["revision_notes"]
    assert note["suggestion"] == "" and note["observation"] == "Chưa rõ ranh giới giữa hai cảnh."
    assert "Gộp thành hai cảnh." not in str(candidate)
    assert all("scene_repair" not in json.loads(c.input_text) for c in calls)
    url = run.split("/draft-runs/")[0]
    response = client.post(run + "/adopt", json={
        "candidate_revision": state["candidate_revision"], "revision": client.get(url).json()["revision"],
    })
    assert response.is_success
    saved = client.get(url).json()
    assert [b["text"] for b in saved["screenplay"]["scenes"][1]["blocks"]] == lines
    doc = PdfReader(BytesIO(exported(client, select(client, saved)[0].json()).content))
    text = " ".join(" ".join(page.extract_text() for page in doc.pages).split())
    assert SALE in text and all(line in text for line in lines)
    assert [q.stage for q in mentor.requests] == ["reasoning", "planning", "evaluation"]
    assert len(outline.requests) == 1 and len(writer.requests) == 2
    assert [q.stage for q in reviewer.requests] == ["screenplay_review"] * (1 + len(lines))
    assert [r["status"] for r in candidate["project"]["screenplay_reviews"]] == ["ready", "ready"]


@pytest.mark.parametrize("wrong", [
    [DONE[0], "Ba dùng kìm bấm hai tấm vé.", DONE[1], DONE[-1]],
    [DONE[0], DONE[1], "Ba cầm kìm bấm một vé.", DONE[-1]],
    [DONE[0], DONE[1], "Ba dùng kìm bấm hai vé.", "Ba ngồi bên con."],
])
@pytest.mark.parametrize("repeat", [False, True])
def test_instrument_writer_repair_is_bounded(drafting, monkeypatch, wrong, repeat):
    client, run, calls = setup_run(drafting, monkeypatch, initial=wrong, repeat=repeat)
    assert resume(client, run).is_success
    state, lines = snapshot(client, run)
    assert ["scene_repair" in json.loads(q.input_text) for q in calls] == [False, False, True]
    if repeat:
        assert not lines and state["status"] == "partial" and state["completed_scenes"] == 1
        resume(client, run)
        assert not snapshot(client, run)[1] and len(calls) == 3
    else:
        assert lines == DONE and state["status"] == "ready"


def test_shared_entry_subject_reaches_pdf_without_repair(drafting, monkeypatch):
    action = "Ba bước vào, cầm dụng cụ bấm hai tấm vé giấy rồi ngồi xuống bên con khi màn ảnh sáng lên."
    lines = [DONE[0], action]
    client, run, calls = setup_run(drafting, monkeypatch, initial=lines,
                                   second=WAIT + action.split(" khi màn ảnh")[0] + ".")
    assert resume(client, run).is_success
    state = client.get(run).json()
    assert state["status"] == "ready"
    assert snapshot(client, run)[1] == lines
    assert len(calls) == 2 and all("scene_repair" not in json.loads(q.input_text) for q in calls)
    url = run.split("/draft-runs/")[0]
    saved = client.post(run + "/adopt", json={
        "candidate_revision": state["candidate_revision"], "revision": client.get(url).json()["revision"],
    }).json()
    doc = PdfReader(BytesIO(exported(client, select(client, saved)[0].json()).content))
    assert action in " ".join(" ".join(page.extract_text() for page in doc.pages).split())


@pytest.mark.parametrize("error", [ProviderUnavailableError, ProviderRateLimitError])
@pytest.mark.parametrize("during_repair", [False, True])
def test_confirmed_writer_refusal_only_blocks_spent_repair(request, monkeypatch, error, during_repair):
    def hook(client, url, run, repair):
        if bool(repair) == during_repair and not refused:
            refused.append(True)
            raise error("failed")

    refused = []
    client, run, calls = setup_run(request.getfixturevalue("drafting"), monkeypatch, hook=hook)
    assert resume(client, run).is_success
    status, lines = snapshot(client, run)
    assert not lines and status["completed_scenes"] == 1
    if not during_repair:
        assert status["can_continue"] and resume(client, run).is_success
        assert snapshot(client, run)[1] == DONE
        return
    assert not status["can_continue"] and status["continue_block_reason"] == "repair_refused"
    response = resume(client, run)
    assert response.status_code == 409 and response.json()["detail"] == status["continue_block_message"]
    assert snapshot(client, run) == (status, lines) and len(calls) == 3

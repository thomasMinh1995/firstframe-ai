"""Review every screenplay excerpt exactly once, including across bounded scene requests."""
import json
from types import SimpleNamespace
from uuid import uuid4

import pytest
from test_gemini_provider import configured  # noqa: F401
from test_review_evidence_selection import SelectionProvider, source_review
from test_projects import project_client  # noqa: F401
from test_screenplay_review import UncheckedSelection, review, reviewing  # noqa: F401

from app.application.ai_provider import (
    MalformedProviderResponseError, ProviderMetadata, ProviderRequestError, ProviderTimeoutError,
    ProviderUnavailableError, StructuredResult,
)
from app.application.draft_workflow import RecordedProvider
from app.application.screenplay_context import ScreenplayContextTooLarge, request_context_size
from app.application.screenplay_review import review_scene, review_sources


class Reader:
    metadata = ProviderMetadata("gemini", "flash-lite", {"max_calls": 24})

    def __init__(self, change=None):
        self.requests = []
        self.change = change

    def request_structured(self, request):
        self.requests.append(request)
        rows = json.loads(request.input_text)["sources"]
        if set(request.response_model.model_fields) == {"craft_issue"}:
            return StructuredResult(request.response_model(craft_issue="none"), "flash-lite")
        checks = [dict(id=row["id"], craft_issue="none", quote="") for row in rows]
        if self.change:
            self.change(checks, rows, len(self.requests))
        return StructuredResult(UncheckedSelection(checks=checks), "flash-lite", raw_output="test")


def sample(n=8):
    review = source_review()
    review.instructions = "Rà cả cảnh."
    scene = review.source_screenplay.scenes[0]
    scene.blocks = [scene.blocks[0].model_copy(update=dict(
        id=str(uuid4()), text=f"Má cất tờ giấy số {i}." if i % 2 == 0 else f"Tờ thứ {i} hả má?",
        kind="dialogue" if i % 2 else "action", speaker="Ngà" if i % 2 else "")) for i in range(n)]
    review.sources = review_sources(review)
    return review


@pytest.mark.parametrize("n", [8, 8, 4, 10, 20], ids=["k1", "k2", "c1", "c2", "cap"])
def test_one_request_per_short_scene_and_one_entry_per_block(n):
    r = sample(n)
    before = r.model_dump()
    provider = Reader()
    result = review_scene(r, provider)
    req, = provider.requests
    data = json.loads(req.input_text)
    expected = [(b.kind, b.speaker, b.text) for b in r.source_screenplay.scenes[0].blocks]
    assert [(s["block_kind"], s["speaker"], s["text"]) for s in data["sources"]] == expected
    assert len({s["id"] for s in data["sources"]}) == n
    assert data["author_request"] == r.instructions
    assert req.stage == "screenplay_review" and 0 < req.timeout_seconds <= 60
    assert request_context_size(req, provider)[0] <= 12000
    assert result.status == "ready" and result.notes == [] and result.model == "flash-lite"
    assert result.prompt_version == "screenplay-review-v9-scene-batches"
    assert result.provider == "gemini" and r.model_dump() == before


def test_split_in_order_with_context_no_duplicate_target_or_truncation():
    r = sample(25)
    blocks = r.source_screenplay.scenes[0].blocks
    blocks[0].text = "Đ" * 1000 + "ừ" * 1000 + "é" * 230
    r.sources = review_sources(r)
    provider = Reader()
    review_scene(r, provider)
    requests = provider.requests
    assert len(requests) >= 2 and all(request_context_size(req, provider)[0] <= 12000 for req in requests)
    groups = [json.loads(req.input_text) for req in requests]
    assert all(1 <= len(data["sources"]) <= 20 for data in groups)
    texts = [s["text"] for group in groups for s in group["sources"]]
    assert "".join(texts) == "".join(b.text for b in blocks)
    for a, b in zip(groups, groups[1:]):
        assert a["sources"][-1]["text"].endswith(b["before"]["text"])
        assert b["sources"][0]["text"].startswith(a["after"]["text"])
        assert b["before"]["speaker"] == a["sources"][-1]["speaker"]
        assert a["after"]["speaker"] == b["sources"][0]["speaker"]


def test_a_late_unaffordable_source_fails_before_sending_any_group():
    r = sample(23)
    r.source_screenplay.scenes[0].blocks[-1].text = "\x01" * 1000
    r.sources = review_sources(r)
    r.instructions = "x" * 4800
    provider = Reader()
    with pytest.raises(ScreenplayContextTooLarge):
        review_scene(r, provider)
    assert provider.requests == []


@pytest.mark.parametrize("issue", ["missing", "extra", "duplicate", "order", "foreign", "other",
                                   "wrong_quote", "wrong_kind", "empty", "invented", "long", "extra_key"])
def test_invalid_coverage_or_evidence_in_second_group_discards_entire_review(issue):
    def modify(rows, src, n):
        rows[0].update(craft_issue="reference", quote=src[0]["text"])
        if n == 1:
            return
        if issue == "missing":
            rows.pop()
        if issue == "extra":
            rows.append(dict(rows[0], id="elsewhere"))
        if issue == "duplicate":
            rows[0]["id"] = rows[-1]["id"]
        if issue == "order":
            rows.reverse()
        if issue == "foreign":
            rows[-1]["id"] = "S2.1"
        if issue == "other":
            rows[0]["quote"] = src[-1]["text"]
        if issue == "wrong_quote":
            rows[0]["quote"] = "người lạ"
        if issue == "wrong_kind":
            rows[0]["craft_issue"] = "dialogue"
        if issue == "empty":
            rows[0]["quote"] = " "
        if issue == "invented":
            rows[1]["quote"] = src[1]["text"]
        if issue == "long":
            rows[0]["quote"] = "a" * 200
        if issue == "extra_key":
            rows[0]["rewrite"] = "Tự viết lại."

    r = sample(23)
    before = r.model_dump()
    reader = Reader(modify)
    with pytest.raises(MalformedProviderResponseError):
        review_scene(r, reader)
    assert len(reader.requests) == 2 and r.model_dump() == before


def test_choices_outrank_any_craft_flags_across_groups():
    r = sample(21)
    r.source_screenplay.scenes[0].blocks[-1].text = "Con gái mở lá thư."
    r.sources = review_sources(r)
    reader = Reader(lambda checks, rows, n: checks[0].update(craft_issue="reference", quote=rows[0]["text"]))
    result = review_scene(r, reader)
    note, = result.notes
    assert note.kind == "intent_mismatch" and len(note.evidence) == 2
    assert note.evidence[0].quote == "Con gái mở lá thư."
    assert len(reader.requests) == 2


def test_evidence_maps_to_the_immutable_source_even_when_only_six_notes_shown():
    def flag(checks, rows, n):
        for check, row in zip(checks, rows):
            check.update(craft_issue="reference", quote=row["text"][0:8])
    r = sample(10)
    reader = Reader(flag)
    result = review_scene(r, reader)
    assert len(reader.requests) == 1 and len(result.notes) == 6
    for note, block in zip(result.notes, r.source_screenplay.scenes[0].blocks):
        evidence, = note.evidence
        assert evidence.source_id == f"block:{block.id}:text" and evidence.quote == block.text


def test_explicit_retry_reuses_first_group_and_retries_only_confirmed_rejections():
    def deny_second(checks, rows, n):
        if n == 2:
            raise ProviderUnavailableError("unavailable")
    reader, r = Reader(deny_second), sample(24)
    run = {"calls": [], "cancel_requested": False}
    store = SimpleNamespace(get_run=lambda *_: run, change=lambda _p, _r, apply: apply(run))
    provider = RecordedProvider(reader, store, "project", "run")
    with pytest.raises(ProviderUnavailableError):
        review_scene(r, provider)
    assert len(reader.requests) == 2 and not r.notes
    assert review_scene(r, provider).status == "ready" and len(reader.requests) == 3
    assert reader.requests[1].input_text == reader.requests[2].input_text
    assert review_scene(r, provider).status == "ready" and len(run["calls"]) == 3
    run["calls"][-1].pop("output")
    with pytest.raises(RuntimeError, match="không gửi lại"):
        review_scene(r, provider)
    assert len(reader.requests) == 3


def test_scene_deadline_is_shared_across_requests(monkeypatch):
    from app.application import screenplay_review
    clock = iter([10, 15, 20, 66, 71])
    monkeypatch.setattr(screenplay_review, "monotonic", lambda: next(clock))
    reader = Reader()
    with pytest.raises(ProviderTimeoutError):
        review_scene(sample(22), reader)
    assert [req.timeout_seconds for req in reader.requests] == [55, 4]


def test_other_providers_keep_the_individual_contract():
    reader = SelectionProvider()
    r = sample()
    result = review_scene(r, reader)
    assert result.prompt_version == r.prompt_version
    assert len(reader.requests) == 8
    assert all(list(q.response_model.model_fields) == ["craft_issue"] for q in reader.requests)


def test_no_extra_call_when_previous_steps_spent_the_budget():
    reader, r = Reader(), sample()
    run = {"calls": [{"key": str(i), "output": {}} for i in range(24)], "cancel_requested": False}
    store = SimpleNamespace(get_run=lambda *_: run, change=lambda _p, _r, apply: apply(run))
    with pytest.raises(ProviderRequestError):
        review_scene(r, RecordedProvider(reader, store, "project", "run"))
    assert not reader.requests and len(run["calls"]) == 24


@pytest.mark.parametrize("bad", ["stale", "missing", "speaker", "empty"])
def test_reject_inconsistent_source_before_any_batch(bad):
    r = sample(3)
    if bad == "stale":
        r.source_screenplay.scenes[0].blocks[-1].text = "Ngoài phạm vi."
    if bad == "missing":
        r.sources = [s for s in r.sources if s.field != "text"]
    if bad == "speaker":
        r.source_screenplay.scenes[0].blocks[1].speaker = "Ngọc"
    if bad == "empty":
        r.source_screenplay.scenes[0].blocks = []
        r.sources = review_sources(r)
    reader = Reader()
    with pytest.raises(MalformedProviderResponseError):
        review_scene(r, reader)
    assert not reader.requests


@pytest.mark.parametrize("valid", [True, False])
def test_gemini_wire_contract_saves_all_or_nothing(configured, monkeypatch, valid):
    import httpx
    from test_gemini_provider import answer
    from app.infrastructure.provider_factory import create_provider

    def post(url, **kwargs):
        configured.append(kwargs)
        data = kwargs["json"]
        schema = data["generationConfig"]["responseJsonSchema"]
        assert schema["required"] == ["checks"]
        rows = json.loads(data["contents"][0]["parts"][0]["text"])["sources"]
        checks = [dict(id=s["id"], craft_issue="none", quote="") for s in rows]
        checks[-1].update(craft_issue="dialogue", quote=rows[-1]["text"])
        return httpx.Response(200, json=answer(json.dumps(dict(checks=checks if valid else checks[1:]))))

    monkeypatch.setattr(httpx, "post", post)
    r = sample(4)
    if valid:
        result = review_scene(r, create_provider())
        note, = result.notes
        assert note.evidence[0].quote == r.source_screenplay.scenes[0].blocks[-1].text
        assert result.parameters["review_groups"] == 1 and result.parameters["reviewed_excerpts"] == 4
    else:
        with pytest.raises(MalformedProviderResponseError):
            review_scene(r, create_provider())
    assert len(configured) == 1 and not r.notes


@pytest.mark.parametrize("invalid", [False, True])
def test_review_endpoint_never_saves_partial_success_or_resends_the_same_request(reviewing, monkeypatch, invalid):
    from app.api.routes import screenplay_reviews
    from test_screenplays import block, edit

    client, _, project, _ = reviewing
    url = f"/api/projects/{project['id']}"
    data = edit(project)
    data["screenplay"]["scenes"][0]["blocks"] = [block(text=f"Ngà nhìn tờ giấy thứ {i}.") for i in range(8)]
    project = client.put(url, json=data).json()
    reader = Reader((lambda checks, *_: checks.pop()) if invalid else None)
    monkeypatch.setattr(screenplay_reviews, "get_review_provider", lambda: reader)
    response, body = review(client, project)
    assert response.status_code == (502 if invalid else 200)
    again = client.post(url + "/screenplay-reviews", json=body)
    saved = client.get(url).json()
    assert saved["screenplay"] == project["screenplay"] and len(reader.requests) == 1
    item, = saved["screenplay_reviews"]
    assert item["status"] == ("failed" if invalid else "ready")
    assert item["prompt_version"] == "screenplay-review-v9-scene-batches"
    assert item["notes"] == [] and again.status_code == 200


@pytest.mark.parametrize("mode", ["gemini", "invalid", "individual"])
def test_review_progress_counts_only_checked_excerpts(mode):
    from app.application.progress import progress_listener

    events = []

    def counts():
        return [(e["completed_excerpts"], e["total_excerpts"])
                for e in events if "completed_excerpts" in e]

    def hold(checks, rows, number):
        if number == 2:
            assert counts() == [(0, 23), (20, 23)]
            if mode == "invalid":
                checks.pop()

    provider = Reader(hold)
    if mode == "individual":
        provider.metadata = ProviderMetadata("ollama", "local")
    token = progress_listener.set(events.append)
    try:
        if mode == "invalid":
            with pytest.raises(MalformedProviderResponseError):
                review_scene(sample(23), provider)
            assert counts() == [(0, 23), (20, 23)]
        elif mode == "individual":
            review_scene(sample(3), provider)
            assert counts() == [(i, 3) for i in range(4)]
        else:
            review_scene(sample(23), provider)
            assert counts() == [(0, 23), (20, 23), (23, 23)]
        assert all(e["type"] == "progress" for e in events)
    finally:
        progress_listener.reset(token)

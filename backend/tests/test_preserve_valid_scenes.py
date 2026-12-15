"""Keep an approved neighbor while correcting the source of a misplaced action."""
from hashlib import sha256
import json
import unicodedata
from uuid import uuid4

import pytest

from app.api.routes import projects
from app.application import scene_suggestions
from app.application.ai_provider import ProviderMetadata, StructuredResult
from app.application.outline_cuts import outline_cut_problem
from app.application.scene_timing import allocate, last_timed_scene
from test_projects import project_client  # noqa: F401
from test_scene_allocations import budgets, saved
from test_scene_outline import update
from test_staging_scene_evidence import scene, source
from test_timed_outline_continuity import prepare

PAIR = "Cảnh hai, Lan chuyển khay đi rồi kéo ghế về phía sáng."
EARLY = "Lan dời khay ra xa."
OK = "Lan nhìn mẹ."
LATER = "Lan chuyển khay đi. Lan kéo ghế về phía sáng."
WRONG = "Lan kéo ghế về phía sáng. Lan chuyển khay đi."


@pytest.mark.parametrize("in_link", [True, False])
@pytest.mark.parametrize("both_bad", [True, False])
@pytest.mark.parametrize("middle", [True, False])
def test_attribute_each_failure_to_its_own_scene(in_link, both_bad, middle):
    left, right = scene(OK if in_link else EARLY), scene(WRONG if both_bad else LATER)
    right.id = "two"
    rows = [left, right]
    n = 2
    if middle:
        start = scene(OK)
        start.id = "start"
        rows.insert(0, start)
        n = 3
    ctx = source(PAIR.replace("hai", str(n)))
    links = {left.id: EARLY} if in_link else {}
    for target in (None, *range(1, n+1)):
        msg = outline_cut_problem(ctx, rows, target=target, transitions=links)
        if target in (None, n-1):
            assert msg and msg.startswith(f"Cảnh {n-1}")
        elif target == n and both_bad:
            assert msg and msg.startswith(f"Cảnh {n}") and "Sai thứ tự" in msg
        else:
            assert not msg


@pytest.mark.parametrize("in_link", [True, False])
@pytest.mark.parametrize("both_bad,repeat", [(False, False), (True, False), (False, True)])
def test_preserve_on_retry(project_client, monkeypatch, in_link, both_bad, repeat):
    client, _ = project_client
    url, p = prepare(client, "Phim 150 giây.", PAIR, "Cảnh hai 90 giây.", idea="Lan dọn dẹp nhà cửa.")
    outline = client.post(url + "/scene-outline", json={"revision": p["revision"]}).json()
    calls, original = [], []

    def observe(name, **fields):
        if name == "outline_raw" and not original:
            original.append(fields["value"][1].model_dump(mode="json"))

    class Provider:
        metadata = ProviderMetadata("fake", "scene", {})

        def request_structured(self, request):
            calls.append(json.loads(request.input_text))
            retry = "handoff_feedback" in calls[-1]
            early = EARLY if not retry or repeat else ""
            result = request.response_model(scenes=[
                dict(title="Lan chờ", characters="Lan", action=OK if in_link else early or OK,
                     transition=early if in_link else ""),
                dict(title="Đổi tựa" if retry else "Cùng làm", characters="Lan",
                     action=WRONG if both_bad and not retry else LATER, transition="Thêm" if retry else "Giữ nguyên.")])
            return StructuredResult(result, "test")

    monkeypatch.setattr(scene_suggestions, "milestone", observe)
    monkeypatch.setattr(projects, "get_scene_provider", Provider)
    res = client.post(url + "/scene-suggestions", json={
        "mode": "list", "request_id": str(uuid4()), "revision": outline["revision"]})
    assert len(calls) == 2
    if repeat:
        assert res.status_code == 422 and "Cảnh 1" in res.text
        assert client.get(url).json()["scene_outline"] == outline["scene_outline"]
        return
    assert res.status_code == 200, res.text
    if both_bad:
        assert not calls[1].get("preserve_scenes")
        assert "Sai thứ tự hành động" in calls[1]["handoff_feedback"]
    else:
        assert calls[1].get("preserve_scenes") == [2]
        assert "lặp ở cảnh 2, câu 1" in calls[1]["handoff_feedback"]
        assert calls[1]["target_scene_seconds"] == calls[0]["target_scene_seconds"] == [60, 90]
        proposal = res.json()["scene_proposals"][-1]
        final = proposal["scenes"][1]

        def digest(row, link):
            return sha256(json.dumps([row, link], sort_keys=True).encode()).hexdigest()

        assert digest(final, proposal["transitions"][final["id"]]) == digest(original[0], "Giữ nguyên.")


def test_canonical_unicode_edit_preserves_budgets_by_id(project_client):
    client, _ = project_client
    text = "Lan thử buộc dây. Lan nhờ cha. Cả hai cùng làm rồi ngồi lại."
    url, p = saved(client, ["Lan ngồi xuống.", text])
    rows = p["scene_outline"]["scenes"]
    rows[1]["action"] = unicodedata.normalize("NFD", text)
    updated = client.put(url, json=update(p, rows)).json()
    assert budgets(updated) == budgets(p) and sum(budgets(p)) == 301
    assert updated["scene_outline"]["scene_budgets"] == p["scene_outline"]["scene_budgets"]
    assert unicodedata.normalize("NFC", updated["scene_outline"]["scenes"][1]["action"]) == text


def test_decomposed_time_instruction_stays_locked():
    from types import SimpleNamespace
    from app.application.outline_cuts import scene_requirements

    rules = scene_requirements(source("Lan dọn dẹp.", unicodedata.normalize("NFD", "Cảnh hai 90 giây.")))
    assert last_timed_scene(rules) == 2
    assert allocate(SimpleNamespace(target=150), 2, rules) == [60, 90]


def test_missing_setup_does_not_hide_a_premature_action_from_retry():
    ctx = source("Cảnh một kết khi cha dừng dịch ghế.", PAIR)
    left, right = scene(EARLY + " Cha dừng dịch ghế."), scene(LATER)
    right.id = "two"
    msg = outline_cut_problem(ctx, [left, right], target=1)
    assert "Thiếu chuyển động" in msg and "lặp ở cảnh 2, câu 1" in msg
    assert not outline_cut_problem(ctx, [left, right], target=2)

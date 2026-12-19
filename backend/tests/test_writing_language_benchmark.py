import json
from pathlib import Path
from collections import Counter

import pytest



def test_frozen_cases_routes_and_exact_diagnostics():
    assert (Path(__file__).parents[1] / "scripts/check_writing_language.py").is_file(), "Missing B0 report tool"
    from scripts import check_writing_language as bench

    cases = list(bench.cases())
    assert len(cases) == len({case["id"] for case in cases}) == 34
    first, second = cases[:2]
    assert first["idea"].startswith("Mẹ nhắc muốn ăn vải đầu mùa.")
    assert second["idea"].startswith("Huy’s mother mentions a craving")
    assert first["target"] == second["target"] == "en"
    assert Counter((c["source"], c["target"], c["route"]) for c in cases[2:]) == {
        (src, dst, route): 4 for src in ("vi", "en") for dst in ("vi", "en") for route in ("draft", "manual")
    }
    assert all("check" not in c for c in cases)


def test_mock_checkpoints_budgets_and_replay_are_not_live_results(tmp_path, monkeypatch):
    import httpx
    from scripts import check_writing_language as bench

    monkeypatch.setattr(httpx, "post", lambda *a, **k: pytest.fail("external call"))
    case = next(bench.cases())
    destination = tmp_path / "fake"
    report = bench.run(case, destination, "fake", 1)
    assert report["error"] and not report["complete"]
    assert report["mode"] == "fake" and report["real_calls"] == 0
    assert report["calls"] == 1 and report["budget"] == 1
    assert report["checkpoint"] is False and report["critic"] is None
    assert report["quality"] == "unscored"
    assert json.loads((destination / "report.json").read_text()) == report
    replay = bench.run(case, tmp_path / "replay", "replay", 1, destination)
    assert replay["mode"] == "replay" and replay["real_calls"] == 0
    assert replay["steps"][0]["stage"] == "reasoning"
    assert replay["error"] and not replay["complete"]
    with pytest.raises(FileExistsError):
        bench.run(case, destination, "fake", 1)
    with pytest.raises(ValueError):
        bench.run(case, tmp_path / "no", "live", 0)


def test_mock_draft_stops_on_simulated_planning_error(tmp_path):
    from scripts import check_writing_language as bench

    sample = next(c for c in bench.cases() if c["route"] == "draft")
    report = bench.run(sample, tmp_path / "mock", "fake", 32)
    assert report["run"] == "interrupted" and not report["complete"]
    assert report["steps"][-1]["error"] == "ProviderTimeoutError"
    assert [entry["stage"] for entry in report["steps"]] == ["reasoning", "planning"]
    assert report["steps"][0]["language_evidence"]["en"] > 0
    assert report["real_calls"] == 0


@pytest.mark.parametrize(
    "source,idea,locked,free,where",
    [
        ("en", "Keep “Ready, team.”", "Mia: 'Ready, team.'", "We have time.", "next"),
        ("vi", "Giữ lời “Mở cửa đi.”", "Lan nói: MỞ CỬA ĐI?", "Đợi tôi một lát.", "same"),
        ("vi", 'Giữ nguyên "Đừng đi!"', "Đu\u031b\u0300ng... đi.", None, None),
        ("en", "Keep «Wait.»", "Wait.", "Waiter, please.", "same"),
        ("en", "Keep ‘Don't run.’", "Mia says, 'DON'T RUN!'", None, None),
        ("en", "Keep “Wait” and “Gate 12.”", "Now, gate 12?", "Gate 123?", "next"),
        ("vi", "Cô vẫy tay.", "Cô vẫy tay.", "Nắng đẹp quá!", "same"),
        ("en", "Keep “Wait.”", "Wait.", None, None),
        ("vi", "Giữ lời “Bé ơi.”", "Mẹ: Bé ơi!", "Bê ơi.", "same"),
        ("en", "Keep “…”", "Mia: “…”", "See you tomorrow.", "next"),
        ("en", "Keep 'No way.'", "No way, I said.", "Now we go.", "same"),
    ],
)
def test_benchmark_revises_only_free_dialogue(tmp_path, monkeypatch, source, idea, locked, free, where):
    report, proposals, reviews = simulate_benchmark(tmp_path, monkeypatch, source, idea, locked, free, where)
    assert not report["error"] and report["real_calls"] == 0
    if free is None:
        assert not proposals and not reviews
        assert report["dialogue"] == "none_unlocked"
        assert not report["complete"]
        return
    target = "second" if where == "next" else "first"
    assert len(proposals) == 1 and proposals[0]["block_ids"] == ["free"]
    assert proposals[0]["dialogue_only"] is True and proposals[0]["scope"] == "blocks"
    assert proposals[0]["target_scene_id"] == target and reviews == [target]
    assert report["dialogue"] == "revised" and report["complete"]


def test_benchmark_silent_case_skips_revision_even_with_spurious_dialogue(tmp_path, monkeypatch):
    report, proposals, reviews = simulate_benchmark(
        tmp_path, monkeypatch, "en", "A silent shift.", "Hello.", None, None, silent=True,
    )
    assert not report["error"] and report["real_calls"] == 0
    assert [p["target_scene_id"] for p in proposals] == reviews == ["first", "second"]
    assert not any(p.get("dialogue_only") for p in proposals)
    assert "dialogue" not in report
    assert report["complete"]  # Technical steps only. Silence is scored separately.


def simulate_benchmark(tmp_path, monkeypatch, source, idea, locked, free, where, *, silent=False):
    import httpx
    from fastapi import testclient
    from scripts import check_writing_language as bench

    language = "vi" if source == "en" else "en"
    case = dict(id="-".join(("H1" if silent else "fixture", source, language)),
                route="manual" if silent else "draft", source=source, target=language, idea=idea,
                revise_dialogue=not silent)
    scenes = [
        dict(id="first", blocks=[dict(id="action", kind="action", text="She waits."),
                                 dict(id="protected", kind="dialogue", text=locked)]),
        dict(id="second", blocks=[]),
    ]
    if free:
        scenes[1 if where == "next" else 0]["blocks"].append(dict(id="free", kind="dialogue", text=free))
    project = dict(id="fixture", revision=1, title="", idea="", constraints=[], answers=[], draft=None,
                   response_language="auto", screenplay=dict(scenes=scenes), screenplay_proposals=[])
    project.update(screenplay_reviews=[], current_screenplay_review_ids=[])
    for scene in scenes:
        scene["source_scene_id"] = scene["id"]
        if not silent:
            project["screenplay_reviews"].append(dict(id=scene["id"], target_scene_id=scene["id"], status="ready"))
            project["current_screenplay_review_ids"].append(scene["id"])
    if silent:
        project.update(
            plan_generations=[dict(draft={"title": "Draft"}, critic_status="reviewed")],
            scene_outline=dict(id="outline", version=1),
            scene_proposals=[dict(id="plan", scenes=scenes)],
        )
    proposals, reviews = [], []

    def handle(request):
        path = request.url.path
        data = json.loads(request.content) if request.content else {}
        if request.method == "PUT":
            project.update(data)
        elif path.endswith("/candidate"):
            project["draft"] = {"title": "Draft"}
            return httpx.Response(200, json=dict(revision=1, project=project))
        elif request.method == "GET" and "/draft-runs/" in path:
            items = [dict(kind=k, status="completed") for k in ("analysis", "intent", "plan", "plan_review", "outline", "draft")]
            writes = [dict(kind="write", scene_id=s["id"], status="completed", result=dict(id=s["id"])) for s in scenes]
            items += writes + [dict(kind="review", status="completed",
                                    children=[dict(w, kind="review_scene") for w in writes])]
            return httpx.Response(200, json=dict(status="ready", workflow_items=items, review_error=None,
                                                candidate_revision=1, completed_scenes=2, total_scenes=2,
                                                target_language=language))
        elif path.endswith("/screenplay-proposals"):
            proposals.append(data)
            preview = next(s for s in scenes if s["id"] == data["target_scene_id"])
            project["screenplay_proposals"].append(dict(status="ready", id=data["request_id"], scene=preview,
                target_scene_id=preview["id"], source_revision=1, block_ids=data.get("block_ids", []),
                dialogue_only=data.get("dialogue_only", False), scope=data.get("scope", "scene")))
        elif path.endswith("/apply"):
            saved = project["screenplay_proposals"][-1]
            saved.update(status="applied", applied_scene=saved["scene"], applied_revision=1)
        elif path.endswith("/screenplay-reviews"):
            reviews.append(data["target_scene_id"])
            project["screenplay_reviews"].append(dict(id=data["request_id"], status="ready", source_revision=1,
                                                       target_scene_id=data["target_scene_id"]))
            project["current_screenplay_review_ids"].append(data["request_id"])
        return httpx.Response(200, json=project)

    monkeypatch.setattr(bench, "cases", lambda: iter([case]))
    client = httpx.Client(transport=httpx.MockTransport(handle), base_url="http://testserver")
    monkeypatch.setattr(testclient, "TestClient", lambda app: client)
    return bench.run(case, tmp_path / "simulated", "fake", 32), proposals, reviews

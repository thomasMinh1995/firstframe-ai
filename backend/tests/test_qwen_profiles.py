import hashlib
import json
import sys

import httpx
import pytest
from pydantic import BaseModel

from app.application.ai_provider import (
    ProviderTimeoutError,
    StructuredRequest,
    strict_json_instructions,
)
from scripts import check_writing_language as bench

SMALL = "qwen2.5:3b"
LARGE = "qwen2.5:7b"
DIGEST = "845dbda0ea48ed749caafd9e6037047aa19acfcfd82e704d7ca97d631a0b697e"


class Result(BaseModel):
    text: str


def install(monkeypatch, *, digest=DIGEST, model=LARGE, status=200):
    sent = []

    def respond(transport, request):
        assert request.url.host == "127.0.0.1" and request.url.port == 11434
        if request.url.path == "/api/tags":
            return httpx.Response(
                200,
                json={
                    "models": [
                        {
                            "name": LARGE,
                            "digest": digest,
                            "details": {"quantization_level": "Q4_K_M"},
                        }
                    ]
                },
            )
        assert request.url.path == "/api/version"
        return httpx.Response(200, json={"version": "0.40.19"})

    def post(url, **kw):
        assert url == "http://127.0.0.1:11434/api/chat" and kw["trust_env"] is False
        sent.append(kw)
        if status == 0:
            raise httpx.ReadTimeout("simulated")
        return httpx.Response(
            status,
            request=httpx.Request("POST", url),
            json={
                "model": model,
                "message": {"content": '{"text":"ok"}'},
                "done": True,
                "prompt_eval_count": 40,
                "eval_count": 2,
            },
        )

    monkeypatch.setattr(httpx.HTTPTransport, "handle_request", respond)
    monkeypatch.setattr(httpx, "post", post)
    return sent


@pytest.mark.parametrize("route", ["manual", "draft"])
def test_actual_7b_selection_for_every_provider_and_wire(monkeypatch, tmp_path, route):
    sent = install(monkeypatch)
    case = next(c for c in bench.cases() if c["route"] == route)
    # The reply is deliberately incompatible with the analysis schema.
    report = bench.run(case, tmp_path / "actual", "live", 2, model=LARGE, bilingual=True)
    assert report["model"] == LARGE and report["digest"] == DIGEST
    assert report["provider_version"] == "0.40.19" and not report["complete"]
    assert [p["model"] for p in report["config"]["providers"]] == [LARGE] * 4
    assert len(sent) == report["real_calls"] == 1
    wire = report["steps"][0]["wire"]
    body = sent[0]["json"]
    assert wire["model"] == body["model"] == LARGE
    assert (
        wire["system_sha256"] == hashlib.sha256(body["messages"][0]["content"].encode()).hexdigest()
    )
    assert wire["options"] == {"temperature": 0.3, "num_ctx": 16384}
    assert wire["status"] == 200 and wire["eval_count"] == 2
    assert report["steps"][0]["schema_sha256"] == wire["schema_sha256"]


def test_unknown_digest_prevents_generation_and_halts_matrix(tmp_path, monkeypatch):
    sent = install(monkeypatch, digest="different")
    out = tmp_path / "out"
    monkeypatch.setattr(
        sys,
        "argv",
        [
            "bench",
            "--model",
            LARGE,
            "--mode",
            "live",
            "--out",
            str(out),
            "--case",
            "matrix",
            "--max-calls",
            "32",
        ],
    )
    with pytest.raises(SystemExit) as error:
        bench.main()
    assert error.value.code and not sent
    (saved,) = out.glob("*/report.json")
    report = json.loads(saved.read_text())
    assert report["measurement_error"] and report["real_calls"] == 0 and not report["complete"]


def test_model_substitution_invalidates_result(monkeypatch, tmp_path):
    sent = install(monkeypatch, model=SMALL)
    r = bench.run(next(bench.cases()), tmp_path / "wrong", "live", 2, model=LARGE)
    assert len(sent) == r["real_calls"] == 1
    assert r["measurement_error"] and not r["complete"]


@pytest.mark.parametrize("status", [0, 503])
def test_failed_sends_are_counted_and_not_retried(monkeypatch, tmp_path, status):
    sent = install(monkeypatch, status=status)
    r = bench.run(next(bench.cases()), tmp_path / "error", "live", 3, model=LARGE)
    assert len(sent) == r["real_calls"] == 1
    assert not r["complete"] and not r.get("measurement_error")
    assert r["steps"][0]["wire"]["status"] == (status or None)


def test_send_33_blocked_and_shorter_review_timeout_preserved(monkeypatch, tmp_path):
    sent = install(monkeypatch)
    report = {"steps": [], "real_calls": 0, "budget": 32, "mode": "live", "profile_model": LARGE}
    provider = bench.Capture(report, tmp_path, None)
    req = StructuredRequest("Read", "test", Result, stage="screenplay_review", timeout_seconds=7)
    for _ in range(32):
        assert provider.request_structured(req).output.text == "ok"
    with pytest.raises(ProviderTimeoutError):
        provider.request_structured(req)
    assert len(sent) == report["real_calls"] == 32 and report["budget_reached"]
    assert sent[0]["json"]["messages"][0]["content"] == strict_json_instructions(req)
    assert sent[0]["json"]["format"] == Result.model_json_schema()
    assert report["steps"][0]["wire"]["timeout"] == sent[0]["timeout"] == 7
    assert sent[0]["json"]["options"] == {"temperature": 0.0, "num_ctx": 16384, "num_predict": 4096}


def test_fake_and_replay_do_not_use_network_or_cross_models(tmp_path, monkeypatch):
    def forbidden(*a, **kw):
        pytest.fail("network")

    monkeypatch.setattr(httpx.HTTPTransport, "handle_request", forbidden)
    case = next(bench.cases())
    original = tmp_path / "fake"
    fake = bench.run(case, original, "fake", 1)
    assert fake["profile_model"] == SMALL and fake["real_calls"] == 0
    with pytest.raises(ValueError):
        bench.run(case, tmp_path / "bad", "replay", 1, original, model=LARGE)
    with pytest.raises(ValueError):
        bench.run(case, tmp_path / "unknown", "live", 1, model="other")
    path = original / "step-0.json"
    old = json.loads(path.read_text())
    path.write_text(json.dumps(dict(old, schema_sha256="different")))
    r = bench.run(case, tmp_path / "replay", "replay", 1, original)
    assert r["real_calls"] == 0 and not r["complete"] and "error" in r["steps"][0]
    old.pop("schema_sha256")
    path.write_text(json.dumps(old))
    bad = bench.run(case, tmp_path / "no-hash", "replay", 1, original)
    assert not bad["legacy_replay"] and "error" in bad["steps"][0]
    fake.pop("runner_files")
    fake.pop("profile_model")
    fake["model"] = SMALL
    (original / "report.json").write_text(json.dumps(fake))
    legacy = bench.run(case, tmp_path / "old", "replay", 1, original)
    assert legacy["legacy_replay"] and legacy["real_calls"] == 0 and not legacy["complete"]
    assert "error" not in legacy["steps"][0]

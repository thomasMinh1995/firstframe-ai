import httpx
import pytest


@pytest.mark.parametrize("backend", ["vertex", "", "unknown"])
def test_developer_probe_cannot_bypass_backend_selection(monkeypatch, backend):
    from scripts.gemini_probe import probe

    monkeypatch.setenv("GEMINI_BACKEND", backend)
    monkeypatch.setenv("GEMINI_API_KEY", "test-only")
    with pytest.raises(ValueError, match="GEMINI_BACKEND"):
        probe("gemini-test", lambda *a, **kw: pytest.fail("unexpected Developer request"))


def test_gemini_probe_checks_config_before_sending(monkeypatch):
    from scripts.gemini_probe import probe

    monkeypatch.delenv("GEMINI_API_KEY", raising=False)
    with pytest.raises(ValueError, match="GEMINI_API_KEY"):
        probe("gemini-test", lambda *a, **kw: pytest.fail("network"))


@pytest.mark.parametrize("mode", ["ok", "schema", "limited", "empty"])
def test_gemini_probe_one_call_and_no_sensitive_output(mode, monkeypatch):
    from scripts.gemini_probe import probe

    monkeypatch.setenv("GEMINI_API_KEY", "test-only")
    calls = []

    def post(url, *, headers, json, timeout):
        calls.append(url)
        assert headers["x-goog-api-key"] == "test-only" and "test-only" not in url
        schema = json["generationConfig"]["responseJsonSchema"]
        assert set(schema["properties"]) == {"scene", "requirement", "problem", "evidence"}
        if mode == "limited":
            return httpx.Response(429, text="test-only")
        if mode == "empty":
            return httpx.Response(200, json={"candidates": []})
        answer = '{"problem":"", "scene":0}' if mode == "ok" else '{"scene":-1}'
        return httpx.Response(
            200,
            json={
                "candidates": [{"content": {"parts": [{"text": answer}]}, "finishReason": "STOP"}],
                "modelVersion": "actual-model",
                "usageMetadata": {"totalTokenCount": 89},
            },
        )

    if mode == "ok":
        report = probe("gemini-test", post)
        assert report["model"] == "actual-model" and report["tokens"] == 89
        assert "test-only" not in str(report)
    else:
        with pytest.raises(RuntimeError, match="429" if mode == "limited" else "invalid") as exc:
            probe("gemini-test", post)
        assert "test-only" not in str(exc.value)
    assert len(calls) == 1


def test_gemini_probe_flags_prepaid_billing_without_retry(monkeypatch):
    from scripts.gemini_probe import probe

    monkeypatch.setenv("GEMINI_API_KEY", "test-only")
    calls = []

    def payment_required(*args, **kwargs):
        calls.append(True)
        return httpx.Response(402, text="private response")

    with pytest.raises(RuntimeError, match=r"HTTP 402.*billing.*No retry") as failure:
        probe("gemini-test", payment_required)
    assert "private response" not in str(failure.value)
    assert len(calls) == 1

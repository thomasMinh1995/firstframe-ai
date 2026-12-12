from types import SimpleNamespace

import pytest


def test_langfuse_setup_rejects_unknown_target_or_missing_key():
    from scripts.langfuse_setup import validate

    for url in (
        "http://jp.cloud.langfuse.com",
        "https://jp.cloud.langfuse.com.example.org",
        "https://localhost",
        "https://jp.cloud.langfuse.com@elsewhere.test",
    ):
        with pytest.raises(ValueError, match="LANGFUSE_BASE_URL"):
            validate(url, "fake-public", "fake-secret")
    with pytest.raises(ValueError, match="LANGFUSE_SECRET_KEY"):
        validate("https://jp.cloud.langfuse.com", "fake-public", " ")


def test_langfuse_setup_requires_same_trace_and_benchmark_tags():
    from scripts.langfuse_setup import matches

    trace = SimpleNamespace(trace_id="abc", environment="staging", tags=["benchmark", "qa-338"])
    assert matches(trace, "abc")
    assert not matches(trace, "other")
    trace.environment = "local"
    assert not matches(trace, "abc")
    trace.environment = "staging"
    trace.tags = ["qa-338"]
    assert not matches(trace, "abc")

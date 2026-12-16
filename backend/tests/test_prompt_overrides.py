from unittest.mock import Mock

import pytest
from test_generate_workflow import FakeProvider

from app.application import workflow_tracing
from app.application.ai_provider import ProviderMetadata
from app.application.workflow import create_story_generation_service


@pytest.mark.parametrize("provider_name,model", [("fake", "fake"), ("ollama", "qwen2.5:3b")])
def test_prompt_overrides_are_per_service(provider_name, model):
    provider = FakeProvider()
    provider.metadata = ProviderMetadata(provider_name, model)
    overrides = {"story_planner": "Test plan", "script_critic_vi": "Test critic"}
    service = create_story_generation_service(provider, prompt_overrides=overrides)
    overrides.clear()
    brief = "Mẹ chờ trong bếp, giữ kết mở."
    service.generate(brief)
    create_story_generation_service(provider).generate(brief)
    first, second = provider.requests[:3], provider.requests[3:]
    assert first[0].instructions == second[0].instructions
    assert [r.instructions for r in first[1:]] == ["Test plan", "Test critic"]
    assert all(r.instructions != other.instructions for r, other in zip(first[1:], second[1:]))


def test_experiment_trace_is_local_and_isolated(monkeypatch):
    monkeypatch.setenv("FIRSTFRAME_ENV", "local")
    monkeypatch.setenv("FIRSTFRAME_LANGFUSE_ENABLED", "true")
    monkeypatch.setenv("FIRSTFRAME_WORKFLOW_TRACING", "false")
    monkeypatch.setenv("LANGFUSE_BASE_URL", "http://127.0.0.1:3210")
    monkeypatch.setenv("no_proxy", "127.0.0.1")

    client = Mock()
    assert workflow_tracing.full_capture_enabled()
    with workflow_tracing.workflow_trace(client, "story_plan", input={"idea": "sample"}) as span:
        workflow_tracing.trace_step("plan_ready")
    span.end.assert_called_once()
    workflow_tracing.trace_step("after")
    span.start_observation.assert_called_once()
    for key, value in [
        ("FIRSTFRAME_ENV", "staging"),
        ("FIRSTFRAME_WORKFLOW_TRACING", "true"),
        ("LANGFUSE_BASE_URL", "https://example.com"),
    ]:
        with monkeypatch.context() as patch:
            patch.setenv(key, value)
            assert not workflow_tracing.full_capture_enabled()
            with workflow_tracing.workflow_trace(client, "story_plan") as disabled:
                assert disabled is None
    client.start_observation.assert_called_once()
    monkeypatch.setenv("no_proxy", "example.invalid")  # An empty value falls back to NO_PROXY.
    monkeypatch.setenv("http_proxy", "http://proxy.invalid")
    assert not workflow_tracing.full_capture_enabled()

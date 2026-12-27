from dataclasses import replace
from types import SimpleNamespace

import httpx
import pytest
from test_gemini_provider import REVIEW, answer, configured, create_provider  # noqa: F401
from test_scene_review_anchors import project_client, proposal  # noqa: F401
from test_targeted_outline_repair import GOOD, Model, send

from app.application import draft_progress
from app.application.ai_provider import MalformedProviderResponseError
from app.application.draft_workflow import RecordedProvider
from app.application.scene_count import SceneCountConflict


@pytest.mark.parametrize("valid", [True, False])
@pytest.mark.usefixtures("configured")
def test_only_confirmed_limit_is_known_and_never_reissued(monkeypatch, valid):
    data = answer('{"partial":')
    data["candidates"][0]["finishReason"] = "MAX_TOKENS"
    if not valid:
        data.pop("usageMetadata")
    calls = []
    monkeypatch.setattr(httpx, "post", lambda *a, **kw: calls.append(kw) or httpx.Response(200, json=data))
    run = {"calls": [], "cancel_requested": False}
    store = SimpleNamespace(get_run=lambda *_: run, change=lambda p, r, apply: apply(run))
    provider = RecordedProvider(create_provider(), store, "p", "r")
    request = replace(REVIEW, stage="scene_generation")
    with pytest.raises(MalformedProviderResponseError):
        provider.request_structured(request)
    call, = run["calls"]
    assert draft_progress.unknown_call(call) != valid
    assert "partial" not in repr(run)
    if valid:
        assert call["usage"]["output"] == 59 and not run["sending"]
        with pytest.raises(MalformedProviderResponseError, match="MAX_TOKENS"):
            provider.request_structured(request)
        assert len(calls) == 1


@pytest.mark.parametrize("repeat", [True, False])
def test_only_one_compact_attempt_with_no_partial_json(proposal, repeat):  # noqa: F811
    from app.application.ai_provider import TruncatedOutline

    prompts = []

    class Limited(Model):
        def request_structured(self, request):
            if request.stage == "scene_generation":
                prompts.append(request)
                if repeat or len(prompts) == 1:
                    raise TruncatedOutline("a" * 64, {"output": 99})
            return super().request_structured(request)

    if repeat:
        with pytest.raises(SceneCountConflict, match="MAX_TOKENS"):
            send(proposal, Limited([GOOD]))
    else:
        assert send(proposal, Limited([GOOD])).scenes[0].action == GOOD
    first, retry = prompts
    assert retry.input_text == first.input_text and first.instructions != retry.instructions

from dataclasses import replace
from types import SimpleNamespace

import httpx
import pytest
from test_draft_runs import begin, drafting  # noqa: F401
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


def test_truncated_then_missing_cast_keeps_diagnostics_without_an_extra_retry(proposal):  # noqa: F811
    from test_stream_closing_cast import RULE, run
    from test_stream_outline_cast_repair import Repair

    from app.application.ai_provider import TruncatedOutline

    class CutThenIncomplete(Repair):
        def request_structured(self, request):
            if not self.requests:
                self.requests.append(request)
                raise TruncatedOutline("a" * 64, {"output": 99})
            return super().request_structured(request)

    engine = CutThenIncomplete()
    with pytest.raises(SceneCountConflict) as blocked:
        run(proposal, engine, [RULE])
    assert blocked.value.outline_hints["2"][:2] == ["speaker_cast", "empty_cast"]
    assert len(engine.requests) == 2


@pytest.mark.parametrize("old_policy", [None, 1, 2, 3, 4, 5, 6])
def test_checkpoint_without_outline_repair_policy_is_not_resumed(drafting, old_policy):  # noqa: F811
    from app.api.routes import draft_runs

    client, providers, project, _, url, body = begin(drafting)
    saved = client.get(url + "/candidate").json()
    before = [len(p.requests) for p in providers]

    def previous_config(run):
        if old_policy is None:
            run["config"].pop("outline_repair_policy")
        else:
            run["config"]["outline_repair_policy"] = old_policy

    draft_runs.store().change(project["id"], body["request_id"], previous_config)
    assert client.get(url).json()["continue_block_reason"] == "configuration_changed"
    assert client.get(url + "/candidate").json() == saved
    assert [len(p.requests) for p in providers] == before

"""An empty proposal has no post-edit state. It can still have invalid evidence."""
import json
from copy import deepcopy
from dataclasses import replace

import pytest
from test_bilingual_plan_feedback import PRIVATE, prepared
from test_generate_workflow import FakeProvider
from test_projects import project_client  # noqa: F401
from test_qwen_writing_profile import FLAG, LARGE, MODELS, PARENT, SMALL, fixtures

from app.application import workflow
from app.application.ai_provider import MalformedProviderResponseError, ProviderMetadata
from app.application.dataset import DatasetStore, capture_workflow
from app.application.review_failure import critic_error_code
from app.application.revision_review import review_context


def evaluate(monkeypatch, directory, *, model=SMALL, label="aligned", suggestion="", flaw=None, enabled=True):
    monkeypatch.setenv(PARENT, "true")
    monkeypatch.setenv(FLAG, str(enabled).lower())
    provider = FakeProvider()
    fixtures(monkeypatch, [provider])
    if model == "gemini":
        provider.metadata = ProviderMetadata("gemini", "flash")
    else:
        provider.metadata = ProviderMetadata("ollama", model)
        provider.local_model_digest = lambda: MODELS[model]
    original = provider.request_structured
    draft = {"title": "The Wait", "logline": "She waits.", "sections": [
        {"title": "Beginning", "content": "She stands at the door."},
        {"title": "Ending", "content": "The room is still."}]}
    author = {"idea": "She waits at the door.", "constraints": ["No dialogue."], "clarifications": []}
    context = review_context(draft, None, author, False)
    before = deepcopy(context)
    source, checked = [], []
    validate = workflow.validate_feedback_for_publication

    def inspect(review, checks, context):
        checked.append([c.model_dump() for c in checks])
        return validate(review, checks, context)

    def reply(req):
        result = original(req)
        data = result.output.model_dump()
        item, = data["reviews"]
        checks = data["decision_checks"]
        item["suggestion"] = suggestion
        for check in checks:
            check.update(suggestion_comparison=label, suggestion_reason="Raw classification.")
        if suggestion.strip() or flaw == "uncertain":
            item["comparison"] = checks[1]["draft_comparison"] = "uncertain"
        if flaw == "other":
            checks[0]["suggestion_comparison"] = "mismatch"
        if flaw == "duplicate":
            checks[0]["decision_id"] = checks[1]["decision_id"]
        if flaw == "quote":
            checks[1]["draft_quote"] = "A different quotation."
        if flaw == "anchor":
            item["card_id"] = "section-1"
        if flaw == "observation":
            item["observation"] = 'She waits beside “a bright window”.'
        if flaw == "language":
            item["observation"] = PRIVATE
        if flaw == "mismatch":
            item["comparison"] = checks[1]["draft_comparison"] = "mismatch"
        if flaw == "skip":
            checks[0]["draft_comparison"] = "mismatch"
        if flaw == "irrelevant":
            checks[1]["draft_comparison"] = "not_applicable"
        output = req.response_model.model_validate(data)
        if flaw == "missing":
            output.decision_checks.pop()
        if flaw == "card":
            output.decision_checks[0].card_ids = ["unknown"]
        if flaw == "multiple":
            output.reviews.append(output.reviews[0])
        raw = json.dumps(data, ensure_ascii=False)
        source.append((output, deepcopy(output.model_dump()), raw))
        return replace(result, output=output, raw_output=raw)

    monkeypatch.setattr(provider, "request_structured", reply)
    monkeypatch.setattr(workflow, "validate_feedback_for_publication", inspect)
    try:
        with capture_workflow("review", {"id": "fixture"}) as run:
            service = workflow.create_story_generation_service(provider)
            result = service.review(author["idea"], draft["title"], draft["logline"], (), "{}", "en", context)
            run.complete({"passed": result.passed})
        return result, source[0][1], checked[0]
    finally:
        assert [r.stage for r in provider.requests] == ["evaluation"] and context == before
        (output, snapshot, raw), = source
        assert output.model_dump() == snapshot
        step, = DatasetStore(directory).records()[-1]["steps"]
        assert step["raw_output"] == raw and step["output"] == snapshot


@pytest.mark.parametrize("model", [SMALL, LARGE])
@pytest.mark.parametrize("suggestion", ["", " \n\t "])
@pytest.mark.parametrize("label", ["aligned", "uncertain", "mismatch", "not_applicable"])
def test_only_post_edit_status_is_derived(monkeypatch, local_dataset_directory, model, suggestion, label):
    result, raw, checked = evaluate(monkeypatch, local_dataset_directory, model=model, label=label, suggestion=suggestion)
    assert result.passed is True and not result.revision_notes
    for original, current in zip(raw["decision_checks"], checked, strict=True):
        assert original["suggestion_comparison"] == label and current["suggestion_comparison"] == "not_applicable"
        assert current["suggestion_reason"].strip() and "Raw classification." not in current["suggestion_reason"]
        assert current == {**original, "suggestion_comparison": "not_applicable",
                           "suggestion_reason": current["suggestion_reason"]}


@pytest.mark.parametrize("flaw,code", [
    ("quote", "invalid_quote"), ("observation", "invalid_quote"), ("anchor", "invalid_quote"),
    ("duplicate", "invalid_decision"), ("missing", "invalid_decision"), ("multiple", "invalid_decision"),
    ("skip", "invalid_decision"), ("irrelevant", "invalid_decision"), ("card", "invalid_card"),
    ("mismatch", "unsafe_suggestion"), ("language", "generated_language_mismatch"),
])
def test_no_other_check_is_skipped(monkeypatch, local_dataset_directory, flaw, code):
    with pytest.raises(MalformedProviderResponseError) as failure:
        evaluate(monkeypatch, local_dataset_directory, flaw=flaw)
    assert critic_error_code(failure.value) == code


@pytest.mark.parametrize("options", [
    {"enabled": False}, {"model": "gemini"}, {"suggestion": "Add dialogue to the scene?"},
    {"suggestion": "Show rain."}, {"suggestion": "Keep the door open?", "flaw": "other"},
    {"suggestion": "Keep the door open?", "label": "uncertain"},
])
def test_no_recovery_for_legacy_or_unsafe_proposals(monkeypatch, local_dataset_directory, options):
    with pytest.raises(MalformedProviderResponseError) as failure:
        evaluate(monkeypatch, local_dataset_directory, **options)
    assert critic_error_code(failure.value) == "unsafe_suggestion"


@pytest.mark.parametrize("suggestion", ["", "Keep the door open?"])
def test_uncertainty_never_becomes_approval(monkeypatch, local_dataset_directory, suggestion):
    result, raw, checked = evaluate(monkeypatch, local_dataset_directory, flaw="uncertain", suggestion=suggestion)
    assert result.passed is None
    note, = result.revision_notes
    assert note.suggestion == suggestion and note.comparison == "uncertain"
    if suggestion:
        assert checked == raw["decision_checks"]


@pytest.mark.parametrize("bad_quote", [True, False])
def test_saved_checkpoint_and_public_failure(project_client, monkeypatch, bad_quote):  # noqa: F811
    client, provider, url, project = prepared(project_client, monkeypatch)
    monkeypatch.setenv(FLAG, "true")
    fixtures(monkeypatch, [provider])
    original = provider.request_structured

    def reply(request):
        result = original(request)
        if request.stage == "evaluation":
            check = result.output.decision_checks[0]
            check.suggestion_comparison = "uncertain"
            if bad_quote:
                check.draft_quote = PRIVATE
        return result

    monkeypatch.setattr(provider, "request_structured", reply)
    response = client.post(url + "/plan/stream?checkpoints=true", json={"revision": project["revision"]})
    events = [json.loads(line) for line in response.text.splitlines()]
    checkpoint = next(e["project"] for e in events if e["type"] == "checkpoint")
    saved = events[-1]["project"]
    generation = saved["plan_generations"][-1]
    assert generation["draft"] == checkpoint["draft"] == saved["draft"]
    assert generation["critic_status"] == ("failed" if bad_quote else "reviewed")
    assert generation.get("critic_error_code") == ("invalid_quote" if bad_quote else None)
    assert bool(saved["feedback"]) != bad_quote and PRIVATE not in response.text
    assert saved == client.get(url).json()
    assert [r.stage for r in provider.requests] == ["reasoning", "planning", "evaluation"]

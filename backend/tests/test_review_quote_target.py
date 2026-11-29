"""A quoted neighbor cannot stand in for the main review target."""
from copy import deepcopy
import json

import pytest

from app.application.ai_provider import MalformedProviderResponseError
from app.application.dataset_corrections import validate_corrections
from app.application.revision_review import review_context
from app.application.workflow import _card_review_schema
from test_decision_checks import checked_output, evaluate
from test_revision_review import context_fixture
from test_projects import develop_project, project_client, start_project


def neighbor_quote(context):
    raw = checked_output(context)
    raw['decision_checks'][-1].update(card_ids=['section-3', 'section-3-part-1'],
                                    draft_quote='Cha bắt máy.')
    return raw


@pytest.mark.parametrize('comparison,suggestion', [('aligned', ''),
    ('mismatch', 'Dừng tại cuộc gọi.'), ('uncertain', '')])
def test_main_review_cannot_quote_only_its_neighbor(comparison, suggestion):
    context = review_context(*context_fixture(), True)
    raw = neighbor_quote(context)
    raw['reviews'][0].update(comparison=comparison, suggestion=suggestion)
    raw['decision_checks'][-1]['draft_comparison'] = comparison
    if suggestion:
        for check in raw['decision_checks']:
            check['suggestion_comparison'] = 'aligned'
    with pytest.raises(MalformedProviderResponseError, match='target'):
        evaluate(raw, context)


def test_old_neighbor_can_be_the_main_target_and_uncertainty_can_lack_quote():
    context = review_context(*context_fixture(), True)
    raw = neighbor_quote(context)
    raw['reviews'][0].update(card_id='section-3', related_card_id='section-3-part-1')
    assert evaluate(raw, context).passed is True
    raw['reviews'][0]['comparison'] = 'uncertain'
    raw['decision_checks'][-1].update(draft_comparison='uncertain', card_ids=[], draft_quote='')
    assert evaluate(raw, context).passed is None


def test_cross_card_quote_must_overlap_actual_target_text():
    draft, previous, author = context_fixture()
    draft['sections'][3]['content'] = 'Cha bắt máy. Anh buông tay. Cắt phim.'
    context = review_context(draft, previous, author, True)
    raw = checked_output(context)
    selected = raw['decision_checks'][-1]
    selected.update(card_ids=['section-3', 'section-3-part-1', 'section-3-part-2'],
                    draft_quote='Cha bắt máy. Anh buông tay.')
    assert evaluate(raw, context).passed is True
    raw['reviews'][0].update(card_id='section-3-part-2', related_card_id='section-3-part-1')
    with pytest.raises(MalformedProviderResponseError, match='target'):
        evaluate(raw, context)


def test_target_contract_is_recorded_without_reinterpreting_old_quotes():
    context = review_context(*context_fixture(), True)
    raw = neighbor_quote(context)
    schema = _card_review_schema(context).model_json_schema()
    step = dict(stage='evaluation', status='completed', output={}, request=dict(
        response_schema=schema, input_text='Card review context (JSON data):\n' + json.dumps(context)))
    sample = dict(status='completed', steps=[step])
    with pytest.raises(ValueError):
        validate_corrections(sample, {'0': raw})
    legacy = deepcopy(sample)
    legacy['steps'][0]['request']['response_schema']['title'] = '_RevisionReviewOutput'
    assert validate_corrections(legacy, {'0': raw})['0'] == raw
    assert legacy['steps'][0]['output'] == {}


@pytest.mark.parametrize('failure', ['wrong_target', 'old_grounded'])
def test_new_contract_failure_keeps_project_and_does_not_retry(project_client, monkeypatch, failure):
    from dataclasses import replace
    from app.application.workflow import _GroundedRevisionReviewOutput
    client, provider = project_client
    project = develop_project(client, start_project(client))
    before = len(provider.requests)
    original = provider.request_structured

    def invalid(request):
        result = original(request)
        if failure == 'old_grounded':
            return replace(result, output=_GroundedRevisionReviewOutput.model_validate(result.output.model_dump()))
        context = json.loads(request.input_text.split('Card review context (JSON data):\n')[1])
        review = result.output.reviews[0]
        other = next(c for c in context['cards'] if c['id'] != review.card_id)
        check = next(c for c in result.output.decision_checks if c.decision_id == review.decision_id)
        check.card_ids = [review.card_id, other['id']]
        check.draft_quote = other['text']
        return result

    monkeypatch.setattr(provider, 'request_structured', invalid)
    url = f"/api/projects/{project['id']}"
    assert client.post(url + '/review', json={'revision': project['revision']}).status_code == 502
    assert client.get(url).json() == project
    assert len(provider.requests) == before + 1

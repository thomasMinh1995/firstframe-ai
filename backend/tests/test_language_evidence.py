"""Synthetic content, independent of the UI string audit and model benchmarks."""
import logging
import unicodedata

import pytest
from test_generate_workflow import FakeProvider
from test_intent_outline import arrange
from test_projects import project_client  # noqa: F401
from test_qwen_writing_profile import FLAG, PARENT, fixtures
from test_scene_staging import generate, staging  # noqa: F401
from test_scene_suggestions import setup, suggest  # noqa: F401
from test_speech_scope import block, scenario

from app.api.schemas.screenplays import SceneWritingResult
from app.application.generated_language import GeneratedLanguageMismatch
from app.application.intent_validation import WARNING
from app.application.screenplay_writing import write_scene
from app.application.workflow import create_story_generation_service

VI = "Cô bước qua cửa rồi đặt tay lên bàn."
EN = "She sits at the table and looks out through the door."
FR = "Pourquoi est-ce que la fille est dans la maison ?"
ES = "¿Por qué está la niña en el jardín con su madre?"


def story(monkeypatch, edit, enabled=True):
    monkeypatch.setenv(PARENT, "true")
    monkeypatch.setenv(FLAG, str(enabled).lower())
    provider = FakeProvider()
    fixtures(monkeypatch, [provider])
    original = provider.request_structured

    def respond(request):
        result = original(request)
        edit(request.stage, result.output)
        return result

    provider.request_structured = respond
    return create_story_generation_service(provider), provider.requests


def explain(monkeypatch, text, target="en", idea="A shadow.", enabled=True):
    def change(_, out):
        out.summary, out.notes, out.missing_information = text, [], []
    service, requests = story(monkeypatch, change, enabled)
    try:
        return service.analyze(idea, response_language=target)
    finally:
        assert len(requests) == 1


@pytest.mark.parametrize("form", ["NFC", "NFD"])
@pytest.mark.parametrize("target,right,wrong", [
    ("vi", VI, EN), ("en", EN, VI), ("vi", VI, FR), ("en", EN, ES),
    ("en", EN, "她为什么还在这里等她的妈妈？"),
])
def test_prose_cannot_hide_a_wrong_sentence_or_new_quotation(monkeypatch, form, target, right, wrong):
    for extra in (wrong, f'“{wrong}”'):
        value = unicodedata.normalize(form, " ".join([right] * 7 + [extra]))
        with pytest.raises(GeneratedLanguageMismatch) as failure:
            explain(monkeypatch, value, target, f'Use “{right}”')
        assert (failure.value.stage, failure.value.field, failure.value.target) == ("reasoning", "summary", target)
        assert wrong not in str(failure.value)


@pytest.mark.parametrize("target,right,quote", [("vi", VI, EN), ("en", EN, VI), ("en", EN, ES)])
def test_only_authorized_span_is_excluded_before_splitting(monkeypatch, caplog, target, right, quote):
    words = quote + " " + quote
    source = f'Keep “{words}”'
    good = f'{right} «{unicodedata.normalize("NFD", words)}»'
    with caplog.at_level(logging.INFO, logger="app.application.generated_language"):
        result = explain(monkeypatch, good, target, source)
    assert result.notes[2].content == good and "result=matched" in caplog.text
    with pytest.raises(GeneratedLanguageMismatch):
        explain(monkeypatch, good + " " + quote, target, source)


@pytest.mark.parametrize("text", ["Dạ.", "XQ-17", "Krzysztof Miłosz", "Przy oknie siedzi malutki kot.", EN + " Przy oknie siedzi kot."])
def test_insufficient_evidence_is_not_a_match(monkeypatch, caplog, text):
    with caplog.at_level(logging.INFO, logger="app.application.generated_language"):
        result = explain(monkeypatch, text)
    assert result.evidence_warning == WARNING
    assert "insufficient_evidence" in caplog.text and "result=matched" not in caplog.text
    assert text not in caplog.text


def test_named_terms_and_short_dialogue(monkeypatch, caplog):
    name = "The Last House On The Left"
    term = "put the hand on the door"
    with caplog.at_level(logging.INFO, logger="app.application.generated_language"):
        explain(monkeypatch, f"{name}. {VI} {term}.", "vi", f'Phim {name}. Giữ nguyên thuật ngữ “{term}”.')
    assert "result=matched" in caplog.text
    p, provider = scenario(monkeypatch, "Lin waits.")
    provider.output = SceneWritingResult(scene={"heading": "Hill", "blocks": [block(text=t) for t in
        ["Mẹ về đi.", "Con chờ mẹ.", "Mẹ ở đây."]]})
    with pytest.raises(GeneratedLanguageMismatch, match="requested language"):
        write_scene(p, provider)
    assert len(provider.requests) == 1


@pytest.mark.parametrize("step,field", [("reasoning", "missing_information"), ("planning", "logline"),
                                        ("evaluation", "suggestions")])
def test_live_adapters_report_exact_field_without_resend(monkeypatch, step, field):
    def change(stage, out):
        if stage != step:
            return
        if field == "logline":
            out.story_plan.logline.text = FR
        else:
            setattr(out, field, [ES])
    service, requests = story(monkeypatch, change)
    with pytest.raises(GeneratedLanguageMismatch) as failure:
        service.generate("Rain falls. " * 55, response_language="en")
    assert (failure.value.stage, failure.value.field) == (step, field)
    assert [r.stage for r in requests] == ["reasoning", "planning", "evaluation"][:len(requests)]
    assert requests[-1].stage == step


def test_outline_detects_unauthorized_language_before_save(setup, monkeypatch):  # noqa: F811
    client, provider, url, p = arrange(setup, monkeypatch, "Rain falls.", [{}, {"purpose": ES}])
    response, _ = suggest(client, p)
    assert response.status_code == 502 and ES not in response.text
    assert response.json()["params"] == {"target": "en", "stage": "scene_generation", "field": "purpose", "scene": 2}
    assert len(provider.requests) == 1 and not client.get(url).json()["applicable_scene_proposal_ids"]


def test_script_detects_wrong_dialogue_without_retry(monkeypatch):
    p, provider = scenario(monkeypatch, "Lin waits.")
    provider.output = SceneWritingResult(scene={"heading": "Hill", "blocks": [block(text=FR)]})
    with pytest.raises(GeneratedLanguageMismatch) as failure:
        write_scene(p, provider)
    assert (failure.value.stage, failure.value.scene, failure.value.field) == ("screenplay_generation", 1, "dialogue")
    assert len(provider.requests) == 1


def test_old_profile_is_unchanged(monkeypatch):
    assert explain(monkeypatch, FR, enabled=False).evidence_warning is None
    with pytest.raises(GeneratedLanguageMismatch):
        explain(monkeypatch, VI, enabled=False)


@pytest.mark.parametrize("enabled", [True, False])
def test_staging_suggestion_respects_the_locked_profile(staging, monkeypatch, enabled):  # noqa: F811
    client, provider, p = staging
    monkeypatch.setenv(PARENT, "true")
    monkeypatch.setenv(FLAG, str(enabled).lower())
    fixtures(monkeypatch, [provider])
    provider.bad = lambda ideas, _: ideas[0].update(suggestion=FR)
    response, _ = generate(client, p)
    assert len(provider.requests) == 1 and response.status_code == (502 if enabled else 200)
    if enabled:
        assert response.json()["params"]["field"] == "suggestion" and FR not in response.text


def test_quoting_the_unmarked_brief_does_not_license_a_new_line(monkeypatch):
    with pytest.raises(GeneratedLanguageMismatch):
        explain(monkeypatch, EN + f' “{VI}”', idea=VI)
    # One word in common with a source term gives no exemption to the rest.
    with pytest.raises(GeneratedLanguageMismatch):
        explain(monkeypatch, VI, idea='Giữ thuật ngữ “cửa”.')


def test_short_dialogue_in_a_long_scene_remains_editable(monkeypatch):
    p, provider = scenario(monkeypatch, "Lin waits.")
    provider.output = SceneWritingResult(scene={"heading": "Hill", "blocks": [block("", EN), block(text="OK.")]})
    result = write_scene(p, provider)
    assert result.status == "ready" and result.scene.blocks[-1].text == "OK."
    assert result.evidence_warning == WARNING and len(provider.requests) == 1

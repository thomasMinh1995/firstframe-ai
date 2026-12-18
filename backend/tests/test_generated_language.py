import json
import unicodedata

import pytest
from test_projects import project_client, start_project

from app.application import generated_language as guard


VI = "Cô nhìn qua cửa sổ rồi trở về căn bếp của mình."
EN = "She steps away from the window and goes back into the kitchen."


@pytest.mark.parametrize("text, expected", [(VI, "vi"), (EN, "en"), ("Mẹ ơi!", "unknown"),
    ("VinUni, lab coach, build phase", "unknown"), ("OK", "unknown"), ("Anh", "unknown"),
    ("Mẹ muốn về. She waits for her son.", "unknown"), ("NỘI. NHÀ – TRƯA", "unknown")])
def test_signal_in_normalized_words_not_just_script(text, expected):
    assert guard.classify(text) == expected
    assert guard.classify(unicodedata.normalize("NFD", text)) == expected


@pytest.mark.parametrize(("target", "wrong", "right"), [("vi", EN, VI), ("en", VI, EN)])
def test_each_paragraph_is_checked_and_errors_do_not_expose_input(target, wrong, right):
    value = right * 6 + "\n\n" + wrong
    with pytest.raises(guard.GeneratedLanguageMismatch) as failure:
        guard.check_generated(target, "planning", {"sections": [value]})
    assert wrong not in str(failure.value)
    assert failure.value.stage == "planning"
    assert failure.value.field == "sections"
    assert failure.value.target == target


def test_quoted_examples_are_not_exempt_unless_locked_in_source():
    for quote in (f'“{VI}”', f'"{VI}"'):
        with pytest.raises(guard.GeneratedLanguageMismatch):
            guard.check_generated("en", "evaluation", {"example": [quote]}, sources=[EN])
        guard.check_generated("en", "evaluation", {"example": [EN + " " + quote]},
                              sources=["Lời thoại đã chọn " + quote])
    with pytest.raises(guard.GeneratedLanguageMismatch):
        guard.check_generated("en", "evaluation", {"example": [f'“{VI}” {VI}']},
                              sources=[f'Buộc giữ “{VI}”'])
    with pytest.raises(guard.GeneratedLanguageMismatch):
        guard.check_generated("en", "planning", {"summary": [VI]}, sources=[VI])


def test_only_exact_source_lines_can_be_kept_in_another_language():
    guard.check_generated("en", "screenplay_generation", {"dialogue": [VI]}, sources=[f'Giữ “{VI}”'])
    with pytest.raises(guard.GeneratedLanguageMismatch):
        guard.check_generated("en", "screenplay_generation", {"dialogue": [VI.replace("bếp", "phòng")]},
                              sources=[f'Giữ “{VI}”'])


def test_group_short_dialogue_separately_from_actions():
    guard.check_generated("en", "screenplay_generation", {"dialogue": ["Mẹ ơi!", "OK"]})
    with pytest.raises(guard.GeneratedLanguageMismatch):
        guard.check_generated("en", "screenplay_generation",
                              {"action": [EN] * 5, "dialogue": ["Con chờ mẹ.", "Mẹ ở đây.", "Con về rồi."]})


def test_http_stream_and_legacy_generate_expose_only_machine_readable_metadata(project_client, monkeypatch):
    client, provider = project_client
    project = start_project(client)
    url = "/api/projects/" + project["id"]
    seen = []

    def mismatch(request):
        seen.append(request.stage)
        guard.check_generated("vi", "reasoning", {"summary": [EN]})

    monkeypatch.setattr(provider, "request_structured", mismatch)
    body = {"revision": project["revision"]}
    normal = client.post(url + "/analyze", json=body)
    stream = client.post(url + "/analyze/stream", json=body)
    assert normal.status_code == 502
    assert EN not in normal.text and EN not in stream.text
    assert project["idea"] not in normal.text and project["idea"] not in stream.text
    error = normal.json()
    assert error["code"] == "generated_language_mismatch"
    assert error["params"] == {"stage": "reasoning", "target": "vi", "field": "summary"}
    assert json.loads(stream.text.strip().splitlines()[-1]) == {"type": "error", **error}
    assert client.get(url).json() == project
    standalone = client.post("/api/generate", json={"idea": project["idea"]})
    assert standalone.status_code == 502
    assert standalone.headers["X-FirstFrame-Error"] == error["code"]
    assert list(standalone.json()) == ["detail"] and EN not in standalone.text
    assert seen == ["reasoning"] * 3


def test_trial_is_explicit_versioned_and_local_to_the_benchmark(tmp_path, monkeypatch):
    from app.application.draft_workflow import configuration
    from scripts import check_writing_language as bench

    monkeypatch.delenv("FIRSTFRAME_BILINGUAL_AI", raising=False)
    original = configuration([])
    assert not guard.bilingual_ai_enabled()
    monkeypatch.setenv("FIRSTFRAME_BILINGUAL_AI", "true")
    assert guard.bilingual_ai_enabled() and configuration([]) != original
    case = next(bench.cases())
    old = bench.run(case, tmp_path / "old", "fake", 1)
    new = bench.run(case, tmp_path / "new", "fake", 1, bilingual=True)
    assert old["config"]["bilingual_ai"] is False and new["config"]["bilingual_ai"] is True
    assert new["real_calls"] == old["real_calls"] == 0
    assert guard.bilingual_ai_enabled()


def test_unknown_is_separate_from_match_and_preserves_the_input():
    short = ["Mẹ ơi!", "OK", "Bình"]
    source = list(short)
    result = guard.check_generated("en", "screenplay_generation", {"heading": short, "action": [EN]})
    assert result == {"heading": "unknown", "action": "en"}
    assert short == source


@pytest.mark.parametrize("setting", ["yes", "on", "false", "0", "1", "other"])
def test_unknown_flag_keeps_legacy_path(monkeypatch, setting):
    monkeypatch.setenv("FIRSTFRAME_BILINGUAL_AI", setting)
    assert not guard.bilingual_ai_enabled()


@pytest.mark.parametrize("extra", [VI, "“" + VI + "”"])
def test_unrelated_generated_text_cannot_reuse_an_exemption_for_a_short_name(extra):
    with pytest.raises(guard.GeneratedLanguageMismatch):
        guard.check_generated("en", "reasoning", {"summary": ['“Lan” ' + extra]},
                              sources=['An author named “Lan”.'])


@pytest.mark.parametrize("quote", [f"'{VI}'", f"«{VI}»", f"‘{VI}’"])
def test_literal_quotes_preserve_only_the_exact_words(quote):
    guard.check_generated("en", "planning", {"sections": [EN + " " + quote]}, sources=[quote])
    with pytest.raises(guard.GeneratedLanguageMismatch):
        guard.check_generated("en", "planning", {"sections": [quote.replace("bếp", "phòng")]}, sources=[quote])


def test_guard_does_not_treat_a_string_as_a_sequence_of_one_letter_samples():
    with pytest.raises(TypeError):
        guard.check_generated("en", "reasoning", {"summary": VI})
    with pytest.raises(ValueError):
        guard.check_generated("auto", "reasoning", {"summary": [VI]})


def test_short_spans_are_checked_together_without_being_diluted_by_long_blocks():
    with pytest.raises(guard.GeneratedLanguageMismatch):
        guard.check_generated("en", "screenplay_generation",
                              {"action": [EN] * 5 + ["Con chờ mẹ.", "Mẹ ở đây.", "Con về rồi."]})

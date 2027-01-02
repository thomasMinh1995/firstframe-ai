"""Source identity and corroboration in the opt-in outline review."""
from types import SimpleNamespace

import pytest
from test_semantic_outline_review import response, row
from test_semantic_pass_evidence import END, JAM, LOCK, STOP

from app.application import semantic_review as sr
from app.application.ai_provider import MalformedProviderResponseError

CAUSE = "Dây mắc vào quai túi."
RULE = "Cảnh một dừng khi Lan dừng tay vì dây mắc."


def verify(lines, rule=RULE, **changes):
    scene = SimpleNamespace(id="s", action=" ".join(lines))
    result = response([row(**changes)])
    before = result.model_dump()
    try:
        return sr.bind(result, sr.requirements({"1": [rule]}, 1), [scene], {"s": STOP if rule == RULE else ""}, [])
    finally:
        assert result.model_dump() == before


@pytest.mark.parametrize("extras", [["1a1", "1a2"], ["1a2", "1a1"], ["1a1"], ["1a2"]])
def test_two_sources_for_one_cause(extras):
    assert not verify([CAUSE, JAM, STOP], quote=STOP, extra_ids=extras)


def test_cause_can_be_primary():
    assert not verify([CAUSE, JAM, STOP], quote=JAM, extra_ids=["1a1", "1a3"])


@pytest.mark.parametrize("other", [
    "Lan nhìn ra sân.", "Dây không mắc.", "Dây sẽ mắc.", "Dây mắc à?",
    "Túi còn mắc.", "Dây mắc vào quai nhưng đã tuột.", "Dây mắc rồi tuột.",
    "Lan nói “Dây còn mắc.”.",
])
@pytest.mark.parametrize("first", [True, False])
def test_unrelated_or_contradictory_evidence(other, first):
    lines = [other, JAM] if first else [JAM, other]
    with pytest.raises(sr.UncertainReview):
        verify(lines + [STOP], quote=STOP, extra_ids=["1a1", "1a2"])


def test_cause_after_stop_is_not_support():
    with pytest.raises(sr.UncertainReview):
        verify([JAM, STOP, CAUSE], quote=STOP, extra_ids=["1a1", "1a3"])


@pytest.mark.parametrize("source,quote", [(END, END[:-1]), (END[:-1], END)])
def test_only_outer_period_can_vary_for_unique_closing(source, quote):
    assert not verify([source], LOCK, quote=quote)


@pytest.mark.parametrize("quote", [
    END.replace("?", "!"), END.replace("Hà", "Hạ"), END.replace("Đi", "đi"),
    END[:-1] + "!", END[:-1] + "..", END.replace("?", ""), END.replace("?", "?."),
])
def test_preserve_spoken_text_and_cue(quote):
    with pytest.raises(MalformedProviderResponseError):
        verify([END], LOCK, quote=quote)


def test_never_tolerate_a_rough_quote_to_authorize_repair():
    with pytest.raises(MalformedProviderResponseError):
        verify([END], "Hà mở hộp.", quote=END[:-1], verdict="FAIL", reason="missing", fix="Mở hộp.")


def test_id_distinguishes_repeated_sentences():
    assert not verify([STOP, JAM, STOP], quote=STOP, source_id="1a3", extra_ids=["1a2"])
    with pytest.raises(sr.UncertainReview):
        verify([STOP, JAM, STOP], quote=STOP, source_id="1a1", extra_ids=["1a2"])


@pytest.mark.parametrize("key", ["1a1", "2a2", "1t1", "1a9"])
def test_id_must_match_scene_field_and_quote(key):
    with pytest.raises(MalformedProviderResponseError):
        verify([JAM, STOP], quote=STOP, source_id=key, extra_ids=["1a1"])


def test_duplicate_primary_id_in_extras():
    with pytest.raises(MalformedProviderResponseError):
        verify([JAM, STOP], quote=STOP, source_id="1a2", extra_ids=["1a1", "1a2"])


def test_explicit_id_and_verbatim_dialogue():
    assert not verify([END], LOCK, quote=END[:-1], source_id="1a1")
    with pytest.raises(MalformedProviderResponseError):
        verify([END], LOCK, quote=END.replace("?", "!"), source_id="1a1")

import pytest
from types import SimpleNamespace
from scripts.writer_filter_benchmark import before, relaxed, verify, extra_gesture
from app.application import scene_development as sd, short_film_beats as sf


def test_before_keeps_original_turn_and_locked_cut_separate():
    plan = SimpleNamespace(actions=["Bà An ngồi xuống."], spoken_beats=set(),
                           reported={}, authored_speech={},
                           closing=SimpleNamespace(speaker="Bà An", text="Đi chưa?"))
    raw = {"lead_ins": {"before_1": "An cúi đầu."},
           "dialogue": [{"speaker": "Huy", "text": "Dạ.", "after_action": 0}]}
    rows = before(plan, [{"lead_in": "before_1"}], raw)
    assert [(r["origin"], r["text"]) for r in rows] == [
        ("dialogue", "Dạ."), ("lead", "An cúi đầu."),
        ("outline", "Bà An ngồi xuống."), ("locked", "Đi chưa?")]
    raw["dialogue"][0]["after_action"] = 2
    with pytest.raises(ValueError):
        before(plan, [{"lead_in": "before_1"}], raw)


def test_gesture_bound_to_present_actor_and_single_action():
    assert extra_gesture("Huy chùng vai.", ["Huy"])
    assert not extra_gesture("Huy chùng vai.", ["An"])
    assert not extra_gesture("Huy chùng vai rồi bước ra cửa.", ["Huy"])
    assert not extra_gesture("Huy chùng vai. Huy hỏi mẹ.", ["Huy"])


def test_patch_scope_and_scene_limits():
    check, order = sd._safe_reaction, sf.in_sequence
    with pytest.raises(RuntimeError):
        with relaxed({}):
            assert sd._safe_reaction is not check and sf.in_sequence is not order
            raise RuntimeError()
    assert sd._safe_reaction is check and sf.in_sequence is order
    with relaxed({"scene_limits": "Chỉ có một động tác."}):
        assert sd._safe_reaction is check and sf.in_sequence is order


@pytest.mark.parametrize("key", ["input", "prompt", "schema", "parsed"])
def test_mismatched_evidence_rejected(key):
    record = {k + "_sha256": "a" * 64 for k in ("input", "prompt", "schema", "parsed")}
    verify(record, record)
    with pytest.raises(ValueError):
        verify(record, {**record, key + "_sha256": "b" * 64})
    with pytest.raises(ValueError):
        verify({}, {})


def test_relax_only_harmless_performance_in_existing_slots():
    limits = {"scene_limits": "Đạo cụ vẫn ở chỗ cũ. Cắt ngay sau câu đã chốt."}
    context = dict(speaker_self_references={}, speaker_addresses={}, allowed_cast=["Huy", "An"],
                   required_coordination_after_action=[], cooperation={}, dialogue_after_action=[1],
                   approved_beats=[{"action": "An nhìn xuống."}, {"action": "An nhìn lên."}])
    turn = {"speaker": "An", "text": "Lạnh quá."}
    previous = [{"speaker": "Huy", "text": "Dạ."}]
    assert not sf.in_sequence(turn, 1, previous, context, ())
    with relaxed(limits):
        assert sd._safe_reaction("Huy chùng vai.", ["Huy"], "", {})
        assert not sd._safe_reaction("Huy chùng vai.", ["An"], "", {})
        assert sf.in_sequence(turn, 1, previous, context, ())
        assert not sf.in_sequence(turn, 1, previous, {**context, "dialogue_after_action": []}, ())
        assert not sf.in_sequence(turn, 1, previous, {**context, "cooperation": {"1": "An"}}, ())
        assert not sf.in_sequence(turn, 1, previous * 2, context, ())
    assert not sf.in_sequence(turn, 1, previous, context, ())


def test_raw_matches_parsed_and_stock_outcome_is_required():
    from scripts.writer_filter_benchmark import verify_receipt
    from app.application.workflow_tracing import fingerprints
    raw = '{"lead_ins":{}}'
    receipt = dict(raw=raw, parsed={"lead_ins": {}}, stored=[{}], **fingerprints(raw=raw))
    verify_receipt(receipt)
    for changed in (dict(parsed={}), dict(raw="{}"), dict(stored=None)):
        with pytest.raises(ValueError):
            verify_receipt({**receipt, **changed})


def test_match_reserves_locked_action_and_line_before_duplicates():
    from scripts.writer_filter_benchmark import ledger
    def beat(origin, text, speaker="", slot=1):
        return dict(origin=origin, text=text, speaker=speaker, slot=slot,
                    kind="dialogue" if speaker else "action")
    original = [beat("lead", "An nhìn xuống. An nhìn lên."), beat("outline", "An nhìn lên."),
                beat("dialogue", "Được rồi.", "Huy", 2), beat("locked", "Được rồi.", "Huy", 2)]
    kept = [beat("lead", "An nhìn xuống. An nhìn lên."), original[-1]]
    result = ledger(original, kept)
    assert [(x["origin"], x["match"]) for x in result] == [
        ("lead", "exact"), ("lead", "absent"), ("outline", "exact"),
        ("dialogue", "absent"), ("locked", "exact")]
    assert all(b["match"] == "unverified" for b in ledger(original, None))
    assert ledger(original, [*kept, beat("dialogue", "Ồ.", "Huy")])[-1]["match"] == "unattributed"
    repeated = [beat("lead", "An nhìn xuống."), beat("outline", "An nhìn lên."),
                beat("lead", "An nhìn xuống.", slot=2)]
    assert [x["match"] for x in ledger(repeated, repeated[1:])] == ["absent", "exact", "exact"]


def test_receipt_applies_schema_defaults_before_matching():
    from pydantic import BaseModel, Field
    from scripts.writer_filter_benchmark import verify_receipt
    from app.application.workflow_tracing import fingerprints

    class Response(BaseModel):
        dialogue: list[str] = Field(default_factory=list)

    r = dict(raw="{}", parsed={"dialogue": []}, stored=[{}], **fingerprints(raw="{}"))
    assert verify_receipt(r, Response).dialogue == []
    with pytest.raises(ValueError):
        verify_receipt({**r, "parsed": {"dialogue": ["Dạ."]}}, Response)


def test_trace_requires_same_scene_model_release_and_writer_value():
    from scripts.writer_filter_benchmark import verify_trace
    from app.application.workflow_tracing import fingerprints
    data = fingerprints(scene="x", prompt="p", input="i", raw="r", parsed="y", schema="s")
    r = dict(sha="v", environment="benchmark", tid="t", model="m", stored=[1], n=1, **data)
    ctx = dict(release="v", env="benchmark", tid="t")
    gen = dict(name="screenplay_generation", model="m", meta=dict(status="completed", **data), **ctx)
    writer = dict(name="writer", meta=dict(scene_number=1, status="completed",
                  **fingerprints(scene="x", value=[1])), **ctx)
    trace = dict(tid="t", rows=[gen, writer])
    verify_trace(r, trace)
    for change in [dict(sha="u"), dict(model="z"), dict(stored=[2]), dict(n=2), dict(tid="x")]:
        with pytest.raises(ValueError):
            verify_trace({**r, **change}, trace)
    with pytest.raises(ValueError):
        verify_trace(r, {**trace, "rows": [gen, gen, writer]})

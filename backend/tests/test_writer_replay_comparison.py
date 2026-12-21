"""Paired replay after a patch is distinct from reproducing a generation."""
import json
from dataclasses import replace
from hashlib import sha256
from uuid import uuid4

import pytest

from scripts import writer_filter_benchmark as bench
from test_performable_scene_time import ScenePerformance
from test_scene_development import basket


@pytest.fixture
def pair():
    proposal = basket(0)
    script = proposal.source_screenplay
    outline = script.source_outline
    source = outline.source
    project = bench.ProjectResponse(
        id=str(uuid4()), revision=3, updated_at="QA", title=source.draft.title,
        idea=source.context.idea, constraints=source.context.constraints, response_language="vi",
        scene_outline=outline, screenplay=script, draft=source.draft, draft_provenance=source.draft_provenance,
        analysis={"artifact_id": str(uuid4()), "summary": "", "missing_information": []},
    )
    data = project.model_dump_json(exclude_computed_fields=True).encode()
    provider = ScenePerformance({2: "Lan nghiêng đầu."})
    output = bench.sw.write_scene(proposal, provider)
    request, = provider.calls
    stored = [b.model_dump(exclude={"id"}) for b in output.scene.blocks]
    parsed = request.response_model.model_validate(provider.args)
    raw = parsed.model_dump_json()
    fields = bench.fingerprints(
        input=request.input_text, parsed=parsed, prompt=bench.strict_json_instructions(request),
        schema=json.dumps(bench.response_schema(request, "gemini"), ensure_ascii=False, sort_keys=True),
        raw=raw, scene=script.scenes[0].id,
    )
    record = dict(n=1, project_sha256=sha256(data).hexdigest(), stored=stored, model=provider.metadata.model,
                  environment="benchmark", sha="old", tid="t", parsed=parsed.model_dump(), raw=raw, **fields)
    ctx = dict(release="old", env="benchmark", tid="t")
    gen = dict(name="screenplay_generation", model=record["model"], meta=dict(status="completed", **fields), **ctx)
    writer = dict(name="writer", meta=dict(scene_number=1, status="completed",
                  **bench.fingerprints(scene=script.scenes[0].id, value=stored)), **ctx)
    return data, record, dict(tid="t", rows=[gen, writer])


def test_independent_recheck_keeps_the_unmodified_replay_strict(pair):
    data, old, trace = pair
    assert bench.compare(data, old)["current"] == old["stored"]
    result = bench.recheck(*pair)
    assert result["status"] == "replayed"
    assert result["current"] == result["original"] == old["stored"]
    assert result["prompt_changed"] is False and result["added_rehearsal"] is False
    assert result["before"][-1]["text"] == result["current"][-1]["text"]
    assert result["ledger"]["original"] == result["ledger"]["current"]
    assert result["performance"]["estimated_seconds"] > 0


def test_report_prompt_change_without_treating_old_output_as_a_new_generation(pair):
    data, old, trace = pair
    old["prompt_sha256"] = trace["rows"][0]["meta"]["prompt_sha256"] = "b" * 64
    with pytest.raises(ValueError, match="prompt"):
        bench.compare(data, old)
    result = bench.recheck(*pair)
    assert result["prompt_changed"] and result["prompt_sha256"] != old["prompt_sha256"]
    assert result["current"] == old["stored"]


@pytest.mark.parametrize("field", ["input", "schema", "parsed", "scene", "raw", "prompt"])
def test_current_observation_cannot_excuse_unrelated_input_or_mismatched_receipts(pair, field):
    _, old, trace = pair
    key = field + "_sha256"
    old[key] = "d" * 64
    if field != "prompt":
        trace["rows"][0]["meta"][key] = old[key]
    with pytest.raises(ValueError):
        bench.recheck(*pair)


@pytest.mark.parametrize("field", ["tid", "sha", "environment", "model", "stored", "parsed", "raw", "n"])
def test_all_provenance_checks_are_mandatory(pair, field):
    data, old, trace = pair
    with pytest.raises(ValueError):
        bench.recheck(data, {**old, field: None}, trace)
    with pytest.raises(ValueError, match="frozen"):
        bench.recheck(data + b" ", old, trace)


def test_rejected_outline_is_separate_from_a_writer_failure(pair, monkeypatch):
    monkeypatch.setattr(bench.sw, "outline_cut_problem", lambda *a, **kw: "Invalid entry")
    monkeypatch.setattr(bench.sw, "write_scene", lambda *a, **kw: pytest.fail("never call Writer"))
    result = bench.recheck(*pair)
    assert result["status"] == "blocked_before_writer"
    assert result["original"] == pair[1]["stored"] and result["current"] is None
    assert result["before"] is None
    pair[1]["raw"] += " "
    with pytest.raises(ValueError, match="Raw"):
        bench.recheck(*pair)


def test_rehearsal_is_the_only_possible_addition_to_the_same_input(pair, monkeypatch):
    old = pair[1]
    call = bench.Replay.request_structured
    provider = ScenePerformance()
    bench.sw.write_scene(basket(0), provider)
    source = provider.data
    source.pop("rehearsal", None)
    core = json.dumps(source, ensure_ascii=False, separators=(",", ":"))
    old["input_sha256"] = pair[2]["rows"][0]["meta"]["input_sha256"] = bench.fingerprints(input=core)["input_sha256"]

    def extended(self, request):
        data = json.loads(request.input_text)
        data["rehearsal"] = {"before_2": ["Lan nghiêng đầu."]}
        if changed:
            data["approved_beats"][0]["action"] = "Lan không đan nữa."
        return call(self, replace(request, input_text=json.dumps(data, ensure_ascii=False, separators=(",", ":"))))

    monkeypatch.setattr(bench.Replay, "request_structured", extended)
    changed = False
    result = bench.recheck(*pair)
    assert result["added_rehearsal"] and result["input_sha256"] != old["input_sha256"]
    changed = True
    with pytest.raises(ValueError, match="input"):
        bench.recheck(*pair)


def test_even_a_verified_generation_cannot_override_a_mismatched_writer_input(pair):
    pair[2]["rows"][1]["meta"]["input_sha256"] = "4" * 64
    with pytest.raises(ValueError, match="Writer input"):
        bench.recheck(*pair)


def test_an_outcome_from_a_different_returned_model_cannot_be_paired(pair):
    pair[1]["response_model"] = "a-different-model"
    with pytest.raises(ValueError, match="returned model"):
        bench.recheck(*pair)


def test_attribute_a_removed_actor_echo_only_between_matching_approved_actions():
    anchor = dict(kind="action", speaker="", text="Bà Thu xếp nan.", origin="outline", slot=0)
    clean = dict(kind="action", speaker="", text="Bà Thu nghiêng đầu.")
    echo = dict(clean, text="Bà Thu " + clean["text"], origin="lead", slot=1)
    end = dict(anchor, text="Bà Thu buông tay.", slot=1)
    rows = [anchor, echo, end]
    for cast in ((), ("Bà Ngân",), ("Bà", "Bà Thu")):
        assert bench.ledger(rows, [anchor, clean, end], cast=cast)[1]["match"] == "absent"
    for output in ([clean, anchor, end], [anchor, end, clean], [anchor, end]):
        assert bench.ledger(rows, output, cast=("Bà Thu",))[1]["match"] == "absent"
    result = bench.ledger(rows, [anchor, clean, end], cast=("Bà Thu",))
    assert [r["match"] for r in result] == ["exact", "actor_echo", "exact"]
    assert result[1]["text"] == echo["text"] and result[1]["index"] == 1
    assert result[1]["rendered"] == clean["text"]


@pytest.mark.parametrize("role", ["outline", "locked", "dialogue"])
def test_no_credit_for_rewriting_a_prescribed_action_or_speech(role):
    speaker = "" if role == "outline" else "Lan"
    item = dict(kind="dialogue" if speaker else "action", speaker=speaker, text="Lan Lan nghiêng đầu.")
    out = bench.ledger([dict(item, origin=role, slot=1)], [dict(item, text="Lan nghiêng đầu.")], cast=("Lan",))
    assert [r["match"] for r in out] == ["absent", "unattributed"]

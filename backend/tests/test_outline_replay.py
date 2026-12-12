"""Only invented QA examples. Private scenes, answers and responses stay outside Git."""

import json
from hashlib import sha256
from types import SimpleNamespace
from unittest.mock import Mock

import pytest

from app.application.ai_provider import StructuredRequest, strict_json_instructions, ProviderTimeoutError
from app.application.scene_suggestions import OutlineCutReview

NAMES = ("A-thu-lai", "B-luot-1", "B-luot-2", "control")
STOP = "Dừng khi con đặt bút xuống."
WARNING = json.dumps({"scene": 1, "problem": "Thừa hành động.", "requirement": STOP, "evidence": "Mẹ mở cửa."})
EMPTY = '{"scene":0,"problem":""}'


def digest(text):
    return sha256(text.encode()).hexdigest()


def bundle():
    pack, qa = {}, {}
    for index, sample in enumerate(NAMES):
        valid = sample == "control"
        action = "Con đặt bút xuống." + ("" if valid else " Mẹ mở cửa.")
        data = {"cut_instructions": {"1": [STOP]}, "action_cuts": {"1": ["con đặt bút xuống"]},
                "scenes": [{"title": f"Nhà {index}", "action": action, "characters": "Mẹ, con", "goal": "", "transition": ""}]}
        request = StructuredRequest("Review cut.", json.dumps(data), OutlineCutReview, stage="outline_cut_review")
        schema = OutlineCutReview.model_json_schema()
        prompt = strict_json_instructions(request)
        hashes = {"input_sha256": digest(request.input_text), "prompt_sha256": digest(prompt),
                  "schema_sha256": digest(json.dumps(schema, ensure_ascii=False, sort_keys=True))}
        pack[sample] = {"stage": request.stage, "parameters": {"timeout_seconds": 180},
                        "request": {**hashes, "instructions": request.instructions, "input_text": request.input_text,
                                    "effective_instructions": prompt, "response_schema": schema, "timeout_seconds": None}}
        qa[sample] = {"hashes": hashes, "findings": {} if valid else {"private-after-cut": 1},
                      "reviews": {digest(WARNING): {"finding": "private-after-cut", "grader": "reader"}}}
    return pack, qa


@pytest.mark.parametrize("problem", ["prompt", "effective", "input", "schema", "hash", "provider", "timeout",
                                      "duplicate", "stage", "missing", "empty_truth", "control_truth"])
def test_whole_set_preflight_before_any_call(problem):
    from scripts.outline_replay import replay
    pack, qa = bundle()
    later = pack[NAMES[2]]
    req = later["request"]
    provider = Mock()
    provider.metadata.parameters = {"timeout_seconds": 180}
    if problem == "prompt":
        req["instructions"] += "!"
    elif problem == "effective":
        req["effective_instructions"] += "!"
    elif problem == "input":
        req["input_text"] += " "
    elif problem == "schema":
        req["response_schema"]["title"] = "Other"
    elif problem == "hash":
        req["input_sha256"] = "0" * 64
    elif problem == "provider":
        provider.metadata.parameters = {"timeout_seconds": 60}
    elif problem == "timeout":
        later["parameters"]["timeout_seconds"] = 240
    elif problem == "duplicate":
        pack[NAMES[2]], qa[NAMES[2]] = pack[NAMES[1]], qa[NAMES[1]]
    elif problem == "stage":
        later["stage"] = "scene_generation"
    elif problem == "missing":
        del pack["control"]
    elif problem == "empty_truth":
        qa[NAMES[2]]["findings"] = {}
    else:
        qa["control"]["findings"] = {"not-clean": 1}
    with pytest.raises(ValueError):
        replay(pack, qa, provider=provider, sample=NAMES[0])
    provider.request_structured.assert_not_called()


def test_parse_schema_grounding_semantics_and_control_are_distinct():
    from scripts.outline_replay import replay
    pack, qa = bundle()
    raw = dict(zip(NAMES, [WARNING, "broken", '{"nested":{"problem":"wrong"}}', WARNING]))
    report = replay(pack, qa, responses=raw)
    first, second, third = report["originals"]
    assert first["detected"] and first["grounded"] and not first["missed"]
    assert second["json_parseable"] is False and second["schema_valid"] is False
    assert third["json_parseable"] and not third["schema_valid"] and third["detected"] is None
    assert report["control"]["false_alarm"] and not report["control"]["grounded"]
    assert report["counts"]["schema_valid"] == 1 and report["counts"]["grounded"] == 1
    assert STOP not in json.dumps(report, ensure_ascii=False)


def test_wrong_warning_can_be_grounded_and_a_miss():
    from scripts.outline_replay import replay
    pack, qa = bundle()
    qa[NAMES[0]]["reviews"][digest(WARNING)]["finding"] = None
    qa[NAMES[1]]["reviews"].clear()
    report = replay(pack, qa, responses=dict(zip(NAMES, [WARNING, WARNING, EMPTY, EMPTY])))
    wrong, unread, silent = report["originals"]
    assert wrong["grounded"] and wrong["missed"] and wrong["false_alarm"]
    assert unread["grounded"] and unread["detected"] is None and unread["missed"] is None
    assert silent["missed"] and not silent["false_alarm"]
    assert not report["control"]["false_alarm"]


def test_one_call_exact_prompt_and_no_answer_key():
    from scripts.outline_replay import replay
    pack, qa = bundle()
    provider = Mock()
    provider.metadata.parameters = {"timeout_seconds": 180}
    provider.request_structured.return_value = SimpleNamespace(raw_output=WARNING, model="fake", usage_details=None)
    report = replay(pack, qa, provider=provider, sample=NAMES[0])
    provider.request_structured.assert_called_once()
    request = provider.request_structured.call_args.args[0]
    assert request.timeout_seconds is None and request.stage == "outline_cut_review"
    assert strict_json_instructions(request) == pack[NAMES[0]]["request"]["effective_instructions"]
    assert "private-after-cut" not in str(request)
    assert report["originals"][0]["detected"] and report["control"] is None


def test_transport_failure_does_not_count_as_negative_or_retry():
    from scripts.outline_replay import replay
    pack, qa = bundle()
    provider = Mock()
    provider.metadata.parameters = {"timeout_seconds": 180}
    provider.request_structured.side_effect = ProviderTimeoutError("timeout")
    row = replay(pack, qa, provider=provider, sample="control")["control"]
    assert row["error_type"] == "ProviderTimeoutError" and row["false_alarm"] is None
    provider.request_structured.assert_called_once()


def test_manual_reading_of_invalid_schema_never_becomes_an_accepted_warning():
    from scripts.outline_replay import replay
    pack, qa = bundle()
    raw = '{"nested":{"problem":"After cut","scene":1}}'
    qa[NAMES[0]]["reviews"][digest(raw)] = {
        "finding": "private-after-cut", "grader": "reader", "scene": 1, "warning": True,
    }
    row = replay(pack, qa, responses={NAMES[0]: raw})["originals"][0]
    assert row["json_parseable"] and not row["schema_valid"] and row["detected"]
    assert not row["actionable"] and row["grounded"] is None


def test_correct_paper_finding_cannot_override_wrong_model_scene():
    from scripts.outline_replay import replay
    pack, qa = bundle()
    wrong = WARNING.replace('"scene": 1', '"scene": 2')
    qa[NAMES[0]]["reviews"][digest(wrong)] = {"finding": "private-after-cut", "grader": "reader"}
    row = replay(pack, qa, responses={NAMES[0]: wrong})["originals"][0]
    assert row["missed"] and row["false_alarm"] and not row["detected"]


def test_saved_response_must_be_bound_to_the_original_sample():
    from scripts.outline_replay import replay
    pack, qa = bundle()
    response = {"raw_output": WARNING, "hashes": qa[NAMES[1]]["hashes"]}
    with pytest.raises(ValueError):
        replay(pack, qa, responses={NAMES[0]: response})


def test_changed_control_cannot_reuse_a_review_prompt():
    from scripts.outline_replay import replay
    pack, qa = bundle()
    req = pack["control"]["request"]
    for key in ("instructions", "effective_instructions"):
        req[key] += "!"
    with pytest.raises(ValueError):
        replay(pack, qa, responses={"control": EMPTY})


def test_control_reuses_prompt_and_schema_but_not_private_input():
    from scripts.outline_replay import make_control, prepare, replay
    pack, qa = bundle()
    pack["control"], qa["control"] = make_control(pack[NAMES[0]])
    control = prepare(pack, qa)["control"]
    assert "Mẹ mở cửa" not in control.input_text
    assert "Con đặt bút xuống." in control.input_text
    answer = {"raw_output": EMPTY, "hashes": qa["control"]["hashes"]}
    result = replay(pack, qa, responses={"control": answer})
    assert result["control"]["false_alarm"] is False and not result["originals"]
    assert all(v == 0 for v in result["counts"].values())


def test_rejects_invalid_qa_scene_before_spending_a_call():
    from scripts.outline_replay import replay
    pack, qa = bundle()
    qa[NAMES[1]]["findings"]["unknown"] = 9
    provider = Mock()
    provider.metadata.parameters = {"timeout_seconds": 180}
    with pytest.raises(ValueError):
        replay(pack, qa, provider=provider, sample=NAMES[0])
    provider.request_structured.assert_not_called()


def test_result_for_a_control_is_kept_separate_from_accepted_wrong_warnings():
    from scripts.outline_replay import replay
    pack, qa = bundle()
    raw = json.dumps({"scene": 1, "problem": "Incorrect warning", "requirement": STOP, "evidence": "Mẹ, con"})
    result = replay(pack, qa, responses={"control": raw})
    assert result["control"]["false_alarm"] and result["control"]["grounded"]
    assert result["counts"]["grounded"] == 0 and result["counts"]["false_alarm"] == 0


@pytest.mark.parametrize("place", ["root", "scene", "staging", "cut"])
def test_pack_with_embedded_qa_is_rejected_even_if_frozen_that_way(place):
    from scripts.outline_replay import replay
    pack, qa = bundle()
    name = NAMES[1]
    req = pack[name]["request"]
    data = json.loads(req["input_text"])
    scene = data["scenes"][0]
    containers = {"root": data, "scene": scene, "staging": scene.setdefault("staging_choices", {}),
                  "cut": data["cut_instructions"]}
    containers[place]["findings"] = ["mock-answer"]
    req["input_text"] = json.dumps(data)
    qa[name]["hashes"]["input_sha256"] = req["input_sha256"] = digest(req["input_text"])
    provider = Mock()
    provider.metadata.parameters = {"timeout_seconds": 180}
    provider.request_structured.return_value = SimpleNamespace(raw_output=EMPTY, model="fake", usage_details=None)
    with pytest.raises(ValueError):
        replay(pack, qa, provider=provider, sample=name)
    provider.request_structured.assert_not_called()


def test_control_matches_scene_fields_sent_by_the_outline_step():
    from app.api.schemas.scenes import Scene
    from scripts.outline_replay import make_control
    original = bundle()[0][NAMES[0]]
    control, _ = make_control(original)
    scene = json.loads(control["request"]["input_text"])["scenes"][0]
    assert set(scene) == (set(Scene.model_fields) - {"id"}) | {"transition"}

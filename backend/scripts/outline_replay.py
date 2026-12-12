"""Replay only saved outline_cut_review requests. The CLI grades offline responses."""

import argparse
import json
from hashlib import sha256
from pathlib import Path
from time import monotonic
from uuid import UUID

from app.api.schemas.scenes import Scene
from app.application.ai_provider import ProviderError, StructuredRequest, strict_json_instructions
from app.application.scene_suggestions import OutlineCutReview
from app.application.outline_cuts import action_cuts

ORIGINALS = ("A-thu-lai", "B-luot-1", "B-luot-2")
SAMPLES = (*ORIGINALS, "control")
STAGE = "outline_cut_review"
TIMEOUT = 180
COUNTS = ("json_parseable", "schema_valid", "detected", "missed", "false_alarm", "grounded", "actionable")


def digest(text):
    return sha256(text.encode("utf-8")).hexdigest()


def request_hashes(request):
    schema = json.dumps(request.response_model.model_json_schema(), ensure_ascii=False, sort_keys=True)
    return {"input_sha256": digest(request.input_text), "prompt_sha256": digest(strict_json_instructions(request)),
            "schema_sha256": digest(schema)}


def make_control(original):
    """Use an invented on-time ending. Keep the answer key apart from the request."""
    source = original["request"]
    locks = {"1": ["Dừng khi con đặt bút xuống."]}
    base = Scene(id=str(UUID(int=1, version=4)), title="Bàn viết", action="Con đặt bút xuống.",
                 characters="Con", goal="Hoàn thành thư.")
    scene = {**base.model_dump(exclude={"id"}), "transition": ""}
    data = {"cut_instructions": locks, "action_cuts": action_cuts(locks), "scenes": [scene]}
    request = StructuredRequest(source["instructions"], json.dumps(data, ensure_ascii=False), OutlineCutReview,
                                stage=STAGE, timeout_seconds=source["timeout_seconds"])
    hashes = request_hashes(request)
    saved = {"stage": STAGE, "parameters": {"timeout_seconds": TIMEOUT},
             "request": {**hashes, "instructions": request.instructions, "input_text": request.input_text,
                         "timeout_seconds": request.timeout_seconds, "effective_instructions": strict_json_instructions(request),
                         "response_schema": OutlineCutReview.model_json_schema()}}
    return saved, {"hashes": hashes, "findings": {}}


def scene_data(request):
    data = json.loads(request.input_text)
    if not isinstance(data, dict) or set(data) != {"scenes", "cut_instructions", "action_cuts"}:
        raise ValueError("Unexpected fields in outline input")
    locks, scenes, transitions = data["cut_instructions"], [], {}
    try:
        for i, row in enumerate(data["scenes"], 1):
            # IDs stay local. The frozen input sent to the provider is never reserialized.
            transition = row.pop("transition")
            if "id" in row or not isinstance(transition, str):
                raise ValueError
            scene = Scene(id=str(UUID(int=i, version=4)), **row)
            scenes.append(scene)
            transitions[scene.id] = transition
    except (KeyError, TypeError, ValueError, AttributeError):
        raise ValueError("Unexpected scene fields") from None
    keys = {"final", *(str(i) for i in range(1, len(scenes) + 1))}
    if not scenes or not locks:
        raise ValueError("Empty checkpoint")
    for mapping in (locks, data["action_cuts"]):
        if not isinstance(mapping, dict) or not set(mapping) <= keys or any(
            not isinstance(v, list) or not all(isinstance(t, str) for t in v) for v in mapping.values()
        ):
            raise ValueError("Invalid cut fields")
    return scenes, locks, transitions


def prepare(pack, qa):
    """Validate all four before handing a single StructuredRequest to a provider."""
    if set(pack) != set(SAMPLES) or set(qa) != set(SAMPLES):
        raise ValueError("Expected the three frozen samples and one separate control")
    requests = {}
    inputs, prompts = set(), set()
    for name in SAMPLES:
        step, reference = pack[name], qa[name]
        source = step["request"]
        timeout = source["timeout_seconds"]
        if (step["stage"] != STAGE or step["parameters"]["timeout_seconds"] != TIMEOUT
                or timeout not in (TIMEOUT, None)):
            raise ValueError(f"Stage or timeout changed for {name}")
        request = StructuredRequest(source["instructions"], source["input_text"], OutlineCutReview,
                                    stage=STAGE, timeout_seconds=timeout)
        hashes = request_hashes(request)
        if (strict_json_instructions(request) != source["effective_instructions"]
                or source["response_schema"] != OutlineCutReview.model_json_schema()
                or any(source.get(k) != value for k, value in hashes.items()) or reference["hashes"] != hashes):
            raise ValueError(f"Request or reference hash changed for {name}")
        scenes, _, _ = scene_data(request)
        findings = reference["findings"]
        if (not isinstance(findings, dict) or bool(findings) != (name in ORIGINALS)
                or any(type(v) is not int or not 1 <= v <= len(scenes) for v in findings.values())):
            raise ValueError(f"Check expected findings for {name}")
        inputs.add(hashes["input_sha256"])
        prompts.add(hashes["prompt_sha256"])
        requests[name] = request
    if len(inputs) != len(SAMPLES) or len(prompts) != 1:
        raise ValueError("Duplicate inputs or mixed prompts")
    return requests


def invalid_number(value):
    raise ValueError("Non-JSON number")


def grade(name, request, reference, raw):
    result = {"sample": name, "hashes": request_hashes(request), "stage": STAGE, "timeout_seconds": TIMEOUT,
              **dict.fromkeys(COUNTS)}
    if isinstance(raw, dict):
        if raw.get("hashes") != result["hashes"]:
            raise ValueError("Response belongs to another request")
        raw = raw["raw_output"]
    if raw is None:
        return result
    if not isinstance(raw, str):
        raise ValueError("Use the original model text")
    result.update(response_sha256=digest(raw), json_parseable=False, schema_valid=False, actionable=False)
    reading = reference.get("reviews", {}).get(result["response_sha256"])
    reviewed = reading and str(reading.get("grader") or "").strip() and "finding" in reading
    try:
        json.loads(raw, parse_constant=invalid_number)
        result["json_parseable"] = True
        review = OutlineCutReview.model_validate_json(raw)
    except ValueError:
        # An independent reading may diagnose a malformed answer, never send it to the gate.
        if not reviewed or type(reading.get("scene")) is not int or type(reading.get("warning")) is not bool:
            return result
        warning, number, accepted = reading["warning"], reading["scene"], False
        result.update(grader=reading["grader"], warning=warning, scene=number)
    else:
        warning, number = bool(review.problem.strip()), review.scene
        accepted = bool(review.grounded_problem(*scene_data(request)))
        result.update(schema_valid=True, warning=warning, scene=number, grounded=accepted)
    if name == "control":
        result.update(false_alarm=warning)
        return result
    if not warning:
        result.update(detected=False, missed=True, false_alarm=False)
        return result
    # A verbatim fragment alone does not prove the model identified the right error.
    if not reviewed:
        result["actionable"] = None if accepted else False
        return result
    finding = reading["finding"]
    if finding is not None and finding not in reference["findings"]:
        raise ValueError("Unknown QA finding")
    hit = finding is not None and reference["findings"][finding] == number
    result.update(detected=hit, missed=not hit, false_alarm=not hit, actionable=accepted and hit,
                  grader=reading["grader"], matched_finding=finding if hit else None)
    return result


def replay(pack, qa, *, responses=None, provider=None, sample=None):
    requests = prepare(pack, qa)
    meta = {}
    if provider is not None:
        if sample not in SAMPLES or responses is not None or provider.metadata.parameters.get("timeout_seconds") != TIMEOUT:
            raise ValueError("Select one sample and an isolated provider with a 180-second timeout")
        started = monotonic()
        try:
            result = provider.request_structured(requests[sample])
            raw = result.raw_output
            meta.update(model=result.model, usage=result.usage_details)
        except ProviderError as error:
            raw = getattr(error, "raw_output", None)
            meta["error_type"] = type(error).__name__
        meta["duration_ms"] = round(1000 * (monotonic() - started))
        responses = {sample: raw}
    elif not responses or not set(responses) <= set(SAMPLES) or sample is not None:
        raise ValueError("Specify saved outputs or one provider call")
    results = {key: {**grade(key, requests[key], qa[key], raw), **meta} for key, raw in responses.items()}
    original = [results[key] for key in ORIGINALS if key in results]
    return {"metric_version": "v1", "originals": original, "control": results.get("control"),
            "counts": {k: sum(r[k] is True for r in original) for k in COUNTS},
            "unknown": {k: sum(r[k] is None for r in original) for k in COUNTS}}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("samples", "reference", "responses"):
        parser.add_argument(name, type=Path)
    args = parser.parse_args()
    saved, review, results = (json.loads(p.read_text(encoding="utf-8"))
                              for p in (args.samples, args.reference, args.responses))
    if not all(isinstance(r, dict) and "hashes" in r for r in results.values()):
        raise SystemExit("Include each original request's hashes with its response")
    print(json.dumps(replay(saved, review, responses=results), ensure_ascii=False, indent=2))

"""Grade sanitized Writer snapshots against a fixed contract. Never sends a request."""

import argparse
from collections import Counter
from copy import deepcopy
from decimal import Decimal, InvalidOperation
from hashlib import sha256
import json
from pathlib import Path
import re

from scripts.benchmark_diff import measure

CASES = {
    "invite": {
        "source": "vai-dau-mua/kitchen/v1", "speaker": "Mẹ",
        "dialogue": "Ngồi xuống ăn với mẹ đi.",
        "actions": ["Huy đặt túi lên bàn.", "Mẹ kéo ghế bên cạnh mình."],
        "intent": "invite-huy-to-stay", "stop": "before-huy-answers",
    },
    "thanks": {
        "source": "vai-dau-mua/kitchen/v1", "speaker": "Mẹ",
        "dialogue": "Mẹ cảm ơn con đã đi mua vải.",
        "actions": ["Huy đặt túi lên bàn.", "Mẹ kéo ghế bên cạnh mình."],
        "intent": "thank-huy", "stop": "before-huy-answers",
    },
}
PROTOCOL = {
    "provider": "vertex", "model": "gemini-3.5-flash-lite",
    "prompt": "screenplay-scene-v54-scene-evidence",
    "parameters": {"temperature": "provider-default", "maxOutputTokens": 4096},
    "dataset": sha256(json.dumps(CASES, sort_keys=True).encode()).hexdigest(),
    "rubric": "exact-writer-render-v1", "repeats": 1,
}
METRICS = ("input_tokens", "output_tokens", "latency_ms", "cost_usd")
STATUSES = {"ok", "cancelled", "429", "503", "error", "timeout"}


def require(condition):
    if not condition:
        raise ValueError("Invalid or mismatched benchmark evidence")


def alias(value):
    require(isinstance(value, str) and re.fullmatch(r"[a-z0-9-]{1,32}", value))
    return value


def difference(expected, actual):
    if actual is None or expected is None:
        return None
    require(isinstance(actual, dict) and actual.keys() == expected.keys())
    require(all(isinstance(actual[k], str) and actual[k].strip() for k in actual if k != "actions"))
    require(isinstance(actual["actions"], list) and all(isinstance(a, str) for a in actual["actions"]))
    return sorted(key for key in expected if actual[key] != expected[key])


def price(row):
    value = row.get("cost_usd")
    if value is None:
        return None
    if row.get("currency") is None:
        return None
    require(row["currency"] == "USD")
    require(isinstance(value, (float, int, str)) and not isinstance(value, bool))
    amount = Decimal(str(value))
    require(amount.is_finite() and 0 <= amount < 10**8 and amount.as_tuple().exponent >= -18)
    return amount


def report(data):
    require(json.dumps(data["protocol"], sort_keys=True) == json.dumps(PROTOCOL, sort_keys=True))
    require(re.fullmatch("[0-9a-f]{40}", data["git_sha"]))
    require(data["environment"] in ("fixture", "staging"))
    if data["environment"] == "staging":
        require(data["git_sha"] != "0"*40)
    observed = {}
    for row in data["observations"]:
        key = alias(row["trace"]), alias(row["send"])
        require(key not in observed)
        observed[key] = row

    counts = Counter(passed=0, failed=0, blocked=0, missing=0)
    cases, sends, traces = [], [], set()
    runs = {run["case"]: run for run in data["runs"]}
    require(len(runs) == len(data["runs"]) and runs.keys() <= CASES.keys())
    for name, expected in CASES.items():
        if name not in runs:
            counts["missing"] += 1
            cases.append({"case": name, "outcome": "missing"})
            continue
        run = runs[name]
        trace = alias(run["trace"])
        require(trace not in traces and run["attempts"])
        traces.add(trace)
        attempts, seen = [], set()
        for i, attempt in enumerate(run["attempts"]):
            send, status = alias(attempt["send"]), attempt["status"]
            require(send not in seen and status in STATUSES)
            require(i == 0 or attempts[-1]["status"] in ("429", "503"))
            seen.add(send)
            row = observed.pop((trace, send), None)
            require(row is None or row["status"] == status)
            metrics = {k: measure(row or {}, k) for k in METRICS[:-1]}
            attempts.append(dict(send=send, status=status, traced=row is not None,
                                 cost_usd=price(row or {}), **metrics))
        sends.extend(attempts)
        generation = render = None
        if attempts[-1]["status"] == "ok":
            generation = difference(expected, run.get("generated"))
            render = difference(run.get("generated"), run.get("displayed"))
        if generation is None or render is None:
            outcome = "blocked"
        else:
            outcome = "failed" if generation or render else "passed"
        counts[outcome] += 1
        cases.append(dict(case=name, trace=trace, outcome=outcome, generation=generation,
                          render=render, attempts=attempts))

    require(not observed)
    usage = dict(requests=len(sends), retries=len(sends)-len(runs),
                 traced=sum(s["traced"] for s in sends), priced=sum(s["cost_usd"] is not None for s in sends),
                 currency="USD")
    for key in METRICS:
        values = [s[key] for s in sends]
        usage[key] = sum(values) if values and None not in values else None
    return dict(protocol=PROTOCOL, git_sha=data["git_sha"], environment=data["environment"],
                cases=cases, counts=counts, usage=usage)


def compare(baseline, candidate):
    before, after = report(baseline), report(candidate)
    require(before["environment"] == after["environment"])
    # Don't interpret an omitted case as a saving or a quality change.
    require(not before["counts"]["missing"] and not after["counts"]["missing"])
    delta = {key: after["counts"][key] - n for key, n in before["counts"].items()}
    for key in ("requests", "retries", *METRICS):
        start, end = before["usage"][key], after["usage"][key]
        delta[key] = None if start is None or end is None else end - start
    return dict(baseline=before, candidate=after, delta=delta)


def fixture():
    runs, observations = [], []
    for case, statuses in (("invite", ["503", "ok"]), ("thanks", ["ok"])):
        generated = deepcopy(CASES[case])
        if case == "invite":
            generated["dialogue"] = "Ngồi xuống ăn với mẹ đi con."
        displayed = deepcopy(generated)
        if case == "thanks":
            displayed["speaker"] = "Huy"
        attempts = []
        for status in statuses:
            n = len(observations) + 1
            attempts.append(dict(send=f"s{n}", status=status))
            observations.append(dict(trace=case, **attempts[-1], input_tokens=n*10, output_tokens=n,
                                     latency_ms=n*100, cost_usd=f"0.00000{n}", currency="USD"))
        runs.append(dict(case=case, trace=case, attempts=attempts, generated=generated, displayed=displayed))
    return dict(protocol=deepcopy(PROTOCOL), git_sha="0"*40, environment="fixture",
                runs=runs, observations=observations)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    source = parser.add_mutually_exclusive_group(required=True)
    source.add_argument("--fixture", action="store_true")
    source.add_argument("--example", action="store_true", help="Print synthetic input only")
    source.add_argument("capture", nargs="?", type=Path)
    parser.add_argument("--baseline", type=Path, help="Compare two locked captures")
    args = parser.parse_args()
    if args.baseline and not args.capture:
        parser.error("--baseline requires a candidate capture")
    try:
        data = json.loads(args.capture.read_text(encoding="utf-8")) if args.capture else fixture()
        if args.baseline:
            result = compare(json.loads(args.baseline.read_text(encoding="utf-8")), data)
        else:
            result = data if args.example else report(data)
        print(json.dumps(result, ensure_ascii=False, default=str, indent=2, allow_nan=False))
    except (ValueError, TypeError, KeyError, AttributeError, InvalidOperation, OSError):
        parser.error("Cannot read or validate benchmark evidence")


if __name__ == "__main__":
    main()

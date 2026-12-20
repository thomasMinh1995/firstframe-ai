"""Offline scorer. Run python -m scripts.score_qwen_g2 BUNDLE.json from backend/."""

import argparse
import hashlib
import json
import math
import re
from collections import Counter
from itertools import product
from pathlib import Path

from scripts.qwen_journeys import complete, draft_ok, unique
from scripts.qwen_profiles import MODELS, fingerprint, runner_files

PUBLIC = "c7d1731cd4d054309d6ae934ce8d88e6ff18127d172a188bd2f53da725a2f651"
HOLDOUT = "8ad03319e4c8db73bb3826938a321f72783454331700c1a81a1e131bd1d8b6e8"
RUBRIC = "74f30924610998fd084ecc93b67e8559ffa5b0e08539539bc497be7c72bacecb"
DIRECTIONS = tuple(f"{s}-{t}" for s, t in product(("vi", "en"), repeat=2))
AXES = ("language", "meaning", "critical")


def require(value):
    if not value:
        raise ValueError("Incomplete or inconsistent campaign evidence")


def keys(group):
    require(group in {"H", "K", "HK"})
    return {f"{p}{i}-{d}" for p, i, d in product("L" + group, "1234", DIRECTIONS)}


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def sha(value):
    return re.fullmatch("[0-9a-f]{64}", value)


def runner_hash():
    files = ("check_writing_language.py", "qwen_profiles.py", "qwen_journeys.py")
    return fingerprint(runner_files(*(Path(__file__).with_name(f) for f in files)))


def validate(m, r):
    key, src, dst = r["id"].split("-")
    model = m["model"]
    require(r["id"] in keys("HK") and (src, dst) == (r["source"], r["target"]))
    require(r["mode"] == "live" and not r.get("measurement_error") and r["seed"] is None)
    require(r["route"] == ("manual" if key[1] in "12" else "draft"))
    require(r["revise_dialogue"] is (key not in {"H1", "K1"}))
    require(r["samples_sha256"] == PUBLIC and r.get("holdout_sha256") in (None, HOLDOUT))
    require(key[0] != "K" or r["holdout_sha256"] == HOLDOUT)
    require(all(r[k] == m[k] for k in ("model", "sha", "runner", "provider_version")))
    require(r.get("profile", "v1") == m["profile"])
    require(
        r["profile_model"] == model
        and r["digest"] == MODELS[model]
        and r["quantization"] == "Q4_K_M"
    )
    require(
        fingerprint(r["runner_files"]) == m["runner"] and fingerprint(r["config"]) == m["config"]
    )
    require(r["config"]["bilingual_ai"] is True)
    require(("qwen_writing" in r["config"]) == (m["profile"] == "v2"))
    providers = [(p["provider"], p["model"]) for p in r["config"]["providers"]]
    require(providers == [("ollama", model)] * 4)
    require(r["budget"] == 32 and r["calls"] == len(r["steps"]) <= 32)
    require(r["real_calls"] == sum("wire" in s for s in r["steps"]))
    if not r["real_calls"]:
        require(r.get("error") == "JourneyStopped" and r.get("http") and not r["complete"])
    require(math.isfinite(r["seconds"]) and r["seconds"] >= 0 and r["complete"] is complete(r))
    for s in r["steps"]:
        require(math.isfinite(s["seconds"]) and s["seconds"] >= 0)
        if "wire" not in s:
            require(s.get("error"))
            continue
        w = s["wire"]
        review = s["stage"] == "screenplay_review" or s.get("prompt") == "card_review_compact_vi"
        options = {"temperature": 0 if review else 0.3, "num_ctx": 16384}
        if s["stage"] in {"screenplay_generation", "screenplay_review"}:
            options["num_predict"] = 4096
        require(
            w["options"] == options
            and 0 < w["timeout"] <= (60 if s["stage"] == "screenplay_review" else 180)
        )
        require(w["timeout"] == min(180, s.get("timeout") or 180))
        require(w["model"] == model and w["schema_sha256"] == s["schema_sha256"])
        require(all(sha(w[k]) for k in ("request_sha256", "system_sha256", "schema_sha256")))
        if w["status"] is not None:
            require(sha(w["response_sha256"]))
        if not s.get("error"):
            require(w["status"] == 200 and w["response_model"] == model)


def read_report(m, item):
    path = Path(item["report"])
    data = path.read_bytes()
    require(path.name == "report.json" and hashlib.sha256(data).hexdigest() == item["sha256"])
    r = json.loads(data, object_pairs_hook=unique)
    validate(m, r)
    files = runner_files(*(p for p in path.parent.glob("*.json") if p != path))
    require(files == r["artifacts"] and "project.json" in files)
    require(len(list(path.parent.glob("step-*.json"))) == r["calls"])
    if r["complete"] and r["route"] == "draft":
        require(draft_ok(*json.loads((path.parent / "draft.json").read_bytes())))
    for i, step in enumerate(r["steps"]):
        raw = json.loads((path.parent / f"step-{i}.json").read_bytes())
        require(all(raw[k] == v for k, v in step.items()))
    return r


def verdict(item, technical):
    a, b = item["ratings"]
    disputed = [k for k in AXES if a[k] != b[k]]
    result = item.get("decision") if disputed else a
    require(result and a["reader"] != b["reader"])
    if disputed:
        require(result["reader"] not in {a["reader"], b["reader"]})
        require(all(result[k] == a[k] for k in AXES if k not in disputed))
    for rating in (a, b, result):
        require(rating["reader"].strip() and rating["evidence"].strip())
        require(all(rating[k] in {"pass", "fail", "unknown"} for k in AXES[:2]))
        require(rating["critical"] in {"clear", "leak", "unknown"})
    passed = (
        technical
        and result["language"] == result["meaning"] == "pass"
        and result["critical"] == "clear"
    )
    return {
        "technical": technical,
        "passed": passed,
        "disputed": disputed,
        **{k: result[k] for k in AXES},
        "first_error": result.get("first_error"),
    }


def table(rows, group):
    require(group in ("H", "K") and set(rows) == keys(group))
    directions = {}
    for direction in DIRECTIONS:
        cases = {k: v for k, v in rows.items() if k.endswith(direction)}
        good = [k for k, v in cases.items() if v["passed"]]
        subgroup = sum(k.startswith(group) for k in good)
        manual = sum(k[1] in "12" for k in good)
        draft = len(good) - manual
        l1 = f"L1-{direction}" in good if direction.endswith("-en") else None
        critical = Counter(v["critical"] for v in cases.values())
        ok = (
            len(good) >= 7
            and min(subgroup, manual, draft) >= 3
            and l1 is not False
            and critical["clear"] == 8
        )
        directions[direction] = dict(
            n=len(cases),
            passed=len(good),
            subgroup=subgroup,
            manual=manual,
            draft=draft,
            l1=l1,
            technical=sum(v["technical"] for v in cases.values()),
            critical=critical,
            meets=ok,
            **{k: Counter(v[k] for v in cases.values()) for k in AXES[:2]},
        )
    return {
        "directions": directions,
        "passed": sum(v["passed"] for v in rows.values()),
        "meets_thresholds": all(d["meets"] for d in directions.values()),
    }


def distribution(data):
    values = sorted(data)
    n = len(values)
    return {
        "n": n,
        **{f"p{p}": values[math.ceil(n * p / 100) - 1] if n else None for p in (50, 95)},
    }


def cost(logs, passed):
    steps = [s for r in logs for s in r["steps"] if "wire" in s]
    seconds = sum(r["seconds"] for r in logs)
    calls = sum(r["real_calls"] for r in logs)
    stages = {s["stage"] for s in steps}
    return {
        "seconds": distribution(r["seconds"] for r in logs),
        "completed": distribution(r["seconds"] for r in logs if r.get("complete")),
        "by_stage": {
            k: distribution(s["seconds"] for s in steps if s["stage"] == k) for k in sorted(stages)
        },
        "calls": calls,
        "total_seconds": seconds,
        "calls_per_minute": calls * 60 / seconds if seconds else None,
        "timeouts": sum(s.get("error") == "ProviderTimeoutError" for s in steps),
        "at_cap": sum(r["real_calls"] == 32 for r in logs),
        "calls_per_pass": calls / passed if passed else None,
        "seconds_per_pass": seconds / passed if passed else None,
    }


def paired(a, b):
    require(a and a.keys() == b.keys())
    result = {"both": 0, "a": 0, "b": 0, "neither": 0, "unknown": 0}
    for k, x in a.items():
        y = b[k]
        label = ("neither", "a", "b", "both")[int(x["passed"]) + 2 * int(y["passed"])]
        result[label] += 1
        result["unknown"] += any(v[z] == "unknown" for v in (x, y) for z in AXES)
    return result


def score(bundle):
    m = bundle["manifest"]
    require(m["model"] in MODELS and m["round"] in {"B0", "G2", "confirmation"})
    require(m["profile"] in {"v1", "v2"} and (m["round"] != "B0" or m["profile"] == "v1"))
    require(re.fullmatch("[0-9a-f]{40}", m["sha"]) and m["scorer"] == digest(Path(__file__)))
    require(m["campaign"] and m["hardware"] and m["provider_version"] and sha(m["order"]))
    require(m["runner"] == runner_hash())
    require(m["samples"] == PUBLIC and m["holdout"] == HOLDOUT and m["rubric"] == RUBRIC)
    require(m["readers"] in {"ai", "human"} and all(sha(m[k]) for k in ("config", "runner")))
    expected = keys(m["group"])
    entries = bundle["entries"]
    require(len(entries) == len(expected) == len({e["blind_id"] for e in entries if e["blind_id"]}))
    require(fingerprint([e["id"] for e in entries]) == m["order"])
    logs, rows, proofs = {}, {}, []
    for e in entries:
        r = read_report(m, e)
        key = r["id"]
        require(key in expected and key not in logs and e["id"] == key)
        logs[key] = r
        for rating in [*e["ratings"], *([e["decision"]] if "decision" in e else [])]:
            require(rating["blind_id"] == e["blind_id"])
        rows[key] = verdict(e, r["complete"])
        proofs.append(r["artifacts"]["project.json"])
    require(len(set(proofs)) == len(entries))
    tables = {}
    for g in m["group"]:
        subset = {k: rows[k] for k in sorted(keys(g))}
        t = table(subset, g)
        t["cost"] = cost([logs[k] for k in subset], t["passed"])
        tables[g] = t
    lock = fingerprint({k: v for k, v in m.items() if k not in {"round", "order"}})
    eligible = (
        m["group"] == "HK"
        and m["round"] != "B0"
        and m["g1"] is True
        and m["readers"] == "human"
        and tables["K"]["meets_thresholds"]
        and all(row["critical"] == "clear" for row in rows.values())
    )
    return {
        "round": m["round"],
        "model": m["model"],
        "readers": m["readers"],
        "g1": m["g1"],
        "lock": lock,
        "tables": tables,
        "eligible": eligible,
        "proofs": proofs,
        "order": list(logs),
        "rows": rows,
        "unique_cost": cost(list(logs.values()), None),
        "first_errors": Counter(v["first_error"] for v in rows.values() if v["first_error"]),
        "disagreements": Counter(axis for v in rows.values() for axis in v["disputed"]),
    }


def confirmed(first, second):
    return (
        first["round"] == "G2"
        and second["round"] == "confirmation"
        and first["eligible"]
        and second["eligible"]
        and first["lock"] == second["lock"]
        and first["order"] == second["order"][::-1]
        and set(first["proofs"]).isdisjoint(second["proofs"])
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("bundle", type=Path)
    args = parser.parse_args()
    try:
        print(json.dumps(score(json.loads(args.bundle.read_bytes(), object_pairs_hook=unique))))
    except (OSError, ValueError, TypeError, KeyError, AttributeError, IndexError):
        parser.error("Insufficient or inconsistent evidence. No decision.")

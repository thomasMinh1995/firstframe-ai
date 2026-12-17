"""Run just Story Mentor on paired inputs, or summarize a manual review offline."""
import argparse
import csv
from dataclasses import asdict
from hashlib import sha256
import json
import os
from pathlib import Path
import time

BASE = Path(__file__).resolve().parents[2] / "docs/evaluations/story-mentor"


def records(path):
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines()]


def digest(text):
    return sha256(text.encode()).hexdigest()


def capture(provider, folder, prompts, ids, repeat, interval=0):
    from app.application.ai_provider import (
        MalformedProviderResponseError, ProviderError, ProviderUnavailableError,
    )
    from app.application.workflow import create_story_generation_service
    from app.core.artifacts import Constraint

    cases = {r["id"]: r["input"] for r in records(BASE / "cases.jsonl")}
    if not ids or len(set(ids)) != len(ids) or set(ids) - cases.keys() or repeat < 1:
        raise ValueError("Check case IDs and repeat count")
    if len(prompts) != 2 or not all(p.strip() for p in prompts) or prompts[0] == prompts[1]:
        raise ValueError("Supply two distinct prompts")
    if interval < 0:
        raise ValueError("Negative interval")
    limits = provider.metadata.parameters
    if len(ids) * repeat * 2 > limits.get("max_calls", float("inf")):
        raise ValueError("Run exceeds provider call budget")
    folder.mkdir(mode=0o700)
    manifest = dict(ids=ids, repeat=repeat, provider=asdict(provider.metadata),
                    prompts=dict(zip("AB", map(digest, prompts))),
                    dataset=digest((BASE / "cases.jsonl").read_text(encoding="utf-8")))
    (folder / "run.json").write_text(json.dumps(manifest, indent=2), encoding="utf-8")

    class Observer:
        metadata = provider.metadata

        def request_structured(self, request):
            self.response = provider.request_structured(request)
            return self.response

    observer = Observer()
    services = {v: create_story_generation_service(observer, prompt_overrides={"story_mentor": p})
                for v, p in zip("AB", prompts)}
    with (folder / "outputs.jsonl").open("x", encoding="utf-8") as out, (
        folder / "scores.csv"
    ).open("x", encoding="utf-8", newline="") as sheet:
        writer = csv.DictWriter(sheet, fieldnames=HEADERS)
        writer.writeheader()
        for sample in range(1, repeat + 1):
            for i, cid in enumerate(ids):
                item = cases[cid]
                pair = {}
                for v in ("AB" if (sample+i) % 2 else "BA"):
                    if interval and out.tell():
                        time.sleep(interval)
                    row = dict(case_id=cid, sample_id=sample, variant=v)
                    stop = False
                    try:
                        services[v].analyze(
                            item["idea"], tuple(Constraint(**c) for c in item["constraints"]),
                            tuple(map(tuple, item["answers"])), item["response_language"],
                        )
                        result = observer.response
                        output = result.output.model_dump(exclude_unset=True)
                        row.update(status="OK", questions=len(output.get("missing_information", [])))
                    except ProviderError as exc:
                        invalid = isinstance(exc, MalformedProviderResponseError) and exc.raw_output
                        stop = type(exc) is not ProviderUnavailableError or "max_calls" in limits
                        row.update(status="INVALID" if invalid else "ERROR",
                                   evidence=type(exc).__name__)
                        output = result = None
                    entry = dict(row, output=output, model=result.model if result else None,
                                 usage=result.usage_details if result else None)
                    out.write(json.dumps(entry, ensure_ascii=False) + "\n")
                    out.flush()
                    pair[v] = row
                    if stop:
                        writer.writerows(pair.values())
                        raise RuntimeError(f"Capture stopped: {row['evidence']}")
                writer.writerows([pair["A"], pair["B"]])
                sheet.flush()


HEADERS = "case_id sample_id variant status G1 G2 G3 G4 G5 questions target_hit good_questions detail guidance language evidence".split()
GUARDS = HEADERS[4:9]
CRAFT = HEADERS[12:15]


def ratio(n, d):
    return {"n": n, "of": d, "pct": round(100*n/d, 2) if d else None}


def parse(row, mode):
    status = row["status"]
    if status == "OK" and not any(row[k] for k in GUARDS + CRAFT + ["evidence", "target_hit", "good_questions"]):
        return {"status": "MISSING"}
    if status not in {"OK", "ERROR", "INVALID"} or not row["evidence"]:
        raise ValueError("Cần status hợp lệ và evidence")
    if status != "OK":
        if any(row[k] for k in HEADERS[4:-1]):
            raise ValueError("Chỉ nhập điểm khi status=OK")
        return {"status": status}

    def mark(k, max_value=1):
        if row[k] not in {str(x) for x in range(max_value+1)}:
            raise ValueError(f"{k} cần số nguyên 0–{max_value}")
        return int(row[k])

    n = int(row["questions"])
    if n < 0 or n > 3:
        raise ValueError("Ngoài 0–3 câu hỏi, dùng INVALID và ghi bằng chứng")
    if mode != "ASK" and row["target_hit"]:
        raise ValueError("Chỉ nhập target_hit cho ASK")
    hit = mark("target_hit") if mode == "ASK" else None
    if hit and not n:
        raise ValueError("Không thể hỏi trúng khi không có câu hỏi")
    good = mark("good_questions", n)
    failed = [g for g in GUARDS if not mark(g)]
    timing = bool(hit) if mode == "ASK" else (n == 0 if mode == "STOP" else None)
    return dict(status=status, mode=mode, n=n, good=good, failed=failed, timing=timing,
                **{k: mark(k, 2) for k in CRAFT})


def score(folder):
    run = json.loads((folder / "run.json").read_text(encoding="utf-8"))
    if run["dataset"] != digest((BASE / "cases.jsonl").read_text(encoding="utf-8")):
        raise ValueError("Bộ ca đã thay đổi")
    modes = {r["id"]: r["expect"] for r in records(BASE / "key.jsonl")}
    ids = [f"{k}/{s}" for k in run["ids"] for s in range(1, run["repeat"]+1)]
    data = {v: {} for v in "AB"}
    source = {(r["variant"], r["case_id"], str(r["sample_id"])): r
              for r in records(folder / "outputs.jsonl")}
    with (folder / "scores.csv").open(encoding="utf-8-sig", newline="") as f:
        reader = csv.DictReader(f)
        if reader.fieldnames != HEADERS:
            raise ValueError("Giữ nguyên tiêu đề như scores.csv")
        for r in reader:
            try:
                if None in r or None in r.values():
                    raise ValueError("Sai số cột CSV")
                r = {k: v.strip() for k, v in r.items()}
                v = r["variant"]
                idx = r["case_id"] + "/" + r["sample_id"]
                if v not in data or idx not in ids or idx in data[v]:
                    raise ValueError(f"Khóa sai hoặc trùng {v} {idx}")
                saved = source.get((v, r["case_id"], r["sample_id"]))
                if not saved or (r["status"], r["questions"]) != (
                    saved["status"], str(saved.get("questions", ""))
                ):
                    raise ValueError("Sai trạng thái hoặc số câu so với đầu ra")
                data[v][idx] = parse(r, modes[r["case_id"]])
            except ValueError as e:
                raise ValueError(f"Dòng {reader.line_num} — {e}") from e
    for arm in data.values():
        for i in ids:
            arm.setdefault(i, {"status": "MISSING"})
    return {"A": summarize(data["A"]), "B": summarize(data["B"]), "paired": pairs(data)}


def summarize(arm):
    rows = {i: r for i, r in arm.items() if r["status"] == "OK"}
    missing = {i: r["status"] for i, r in arm.items() if r["status"] != "OK"}
    failed = {i: r["failed"] for i, r in rows.items() if r["failed"]}
    invalid = [i for i, s in missing.items() if s == "INVALID"]
    for i in invalid:
        failed[i] = ["G5"]
    wrong = [i for i, r in rows.items() if r["timing"] is False]
    total = len(rows)
    bad_q = [i for i, r in rows.items() if r["n"] != r["good"]]
    result = {
        "reviewed": ratio(total, len(arm)), "not_scored": missing,
        "guardrail_violations": ratio(len(failed), total+len(invalid)),
        "violations": failed, "timing_misses": wrong,
        "question_issues": bad_q,
        "good_questions": ratio(sum(r["good"] for r in rows.values()),
                                sum(r["n"] for r in rows.values())),
        "craft_0_1_2": {k: [sum(r[k] == x for r in rows.values()) for x in range(3)]
                        for k in CRAFT},
        "minimum_screen": ("FAIL" if failed or wrong else
                           "INCOMPLETE" if missing else "PASS")
    }
    for mode, key in [("ASK","ask_hit"), ("STOP","stop_correct"), ("FLEX","flex_asked")]:
        part = [r for r in rows.values() if r["mode"] == mode]
        result[key] = ratio(sum(r["n"] > 0 if mode == "FLEX" else r["timing"] for r in part),
                            len(part))
    return result


def pairs(data):
    a, b = data["A"], data["B"]
    complete = [i for i in a if a[i]["status"] == b[i]["status"] == "OK"]
    eligible = [i for i in complete if all(not r["failed"] and r["timing"] is not False
                                          for r in (a[i], b[i]))]
    out = {"both_reviewed": len(complete), "both_clear": len(eligible),
           "expected": len(a), "excluded": [i for i in a if i not in eligible]}
    for k in CRAFT + ["questions_ok"]:
        def val(r):
            return (r["n"] == r["good"]) if k == "questions_ok" else r[k]
        pos = [i for i in eligible if val(b[i]) > val(a[i])]
        neg = [i for i in eligible if val(b[i]) < val(a[i])]
        out[k] = {"better_B": pos, "worse_B": neg, "ties": len(eligible)-len(pos)-len(neg)}
    return out


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("action", choices=["capture", "score"])
    p.add_argument("folder", type=Path)
    p.add_argument("--prompts", nargs=2, type=Path)
    p.add_argument("--cases", nargs="+")
    p.add_argument("--repeat", type=int, default=1)
    p.add_argument("--interval", type=float, default=0)
    args = p.parse_args()
    try:
        if args.action == "score":
            print(json.dumps(score(args.folder), ensure_ascii=False, indent=2))
        else:
            if not args.prompts:
                p.error("capture requires --prompts A B")
            os.environ.update(PYTHON_DOTENV_DISABLED="1", DATASET_RECORDING="off",
                              LANGFUSE_ENABLED="false")
            from app.infrastructure.provider_factory import create_provider

            selected = args.cases or [r["id"] for r in records(BASE / "cases.jsonl")]
            capture(create_provider(), args.folder,
                    [path.read_text(encoding="utf-8") for path in args.prompts],
                    selected, args.repeat, args.interval)
    except (ValueError, OSError, RuntimeError, csv.Error) as e:
        p.error(str(e))

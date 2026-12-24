"""Run both deterministic sequence checks offline. From backend:

    python -m scripts.sequence_benchmark --compare-baseline --verdicts

The frozen binary result records what the old validators did, including
mistakes. A technical failure is never an observation of a narrative error.
"""
import argparse
import json
from dataclasses import dataclass
from hashlib import sha256
from pathlib import Path
from types import SimpleNamespace

from app.api.schemas.projects import AuthorContext
from app.api.schemas.scenes import Scene
from app.api.schemas.screenplays import SceneWritingResult
from app.application.author_sequence import author_order
from app.application.outline_cuts import outline_cut_problem, scene_requirements
from app.application.scene_sequence import SequenceViolation
from app.application.screenplay_writing import _scene_order_error

FIXTURES = Path(__file__).resolve().parents[1] / "tests" / "fixtures"
CORPUS = FIXTURES / "sequence-v1.json"
BASELINE = FIXTURES / "sequence-baseline-v1.json"
EXPECTED = ("PASS", "FAIL", "UNCERTAIN")
BINARY = ("ALLOW", "BLOCK")


@dataclass(frozen=True)
class Sample:
    key: str
    split: str
    label: str
    story: dict
    blocks: tuple[str, ...]
    number: int


def samples(data):
    for group in data["groups"]:
        story = data["stories"][group["story"]]
        for row in group["variants"]:
            actions = tuple(row["text"] if b == "{}" else b for b in group["blocks"])
            yield Sample(row["id"], group["split"], row["label"], story, (story["start"], *actions), data["scene"])


def inputs(sample):
    story = sample.story
    context = AuthorContext(idea=story["idea"], constraints=[story["limit"]], pending_questions=[], clarifications=[])
    scenes = [Scene(id=f"00000000-0000-4000-8000-{n:012d}", characters=story["cast"], location=place,
                    action=story["opening"] if n == 1 else story["idea"].partition(". ")[2])
              for n, place in enumerate(story["places"], 1)]
    return context, scenes


def evaluate(sample, layer, *, semantic=False):
    decisions = [] if semantic else None
    context, scenes = inputs(sample)
    if not author_order(scene_requirements(context, prose_only=True)):
        return "NOT_APPLICABLE"
    n = sample.number
    if layer == "outline":
        scenes[n - 1].action = " ".join(sample.blocks)
        problem = outline_cut_problem(context, scenes, target=n, decisions=decisions)
    elif layer == "writer":
        outline = SimpleNamespace(source=SimpleNamespace(context=context), scenes=scenes)
        target = SimpleNamespace(source_scene_id=scenes[n - 1].id)
        scene = SceneWritingResult(scene=dict(heading=scenes[n - 1].location, blocks=[
            dict(kind="action", speaker="", text=line) for line in sample.blocks
        ])).scene
        try:
            problem = _scene_order_error(SimpleNamespace(source_outline=outline), target, scene, decisions=decisions)
        except SequenceViolation as error:
            problem = str(error)
    else:
        raise ValueError(layer)
    if semantic:
        if not decisions:
            return "NOT_APPLICABLE"
        decision, = decisions
        if bool(problem) != (decision.verdict != "PASS"):
            raise ValueError("Independent blocker or inconsistent sequence adapter")
        return decision.verdict
    return "BLOCK" if problem else "ALLOW"


def observe(data, check=evaluate):
    observed = {layer: {} for layer in data["layers"]}
    for sample in samples(data):
        for layer, rows in observed.items():
            if sample.key in rows:
                raise ValueError(f"Duplicate case {sample.key}")
            try:
                rows[sample.key] = check(sample, layer)
            except Exception as exc:
                rows[sample.key] = "ERROR:" + type(exc).__name__
    return observed


def ratio(count, total):
    return dict(count=count, total=total, rate=count / total if total else "N/A")


def matrix(cases, rows, columns=BINARY):
    cells = {}
    for label in EXPECTED:
        group = [s.key for s in cases if s.label == label]
        cells[label] = {}
        for outcome in columns:
            ids = [k for k in group if rows.get(k) == outcome]
            cells[label][outcome] = dict(count=len(ids), ids=ids)

    def measure(label, outcome):
        row = cells[label]
        return ratio(row[outcome]["count"], sum(c["count"] for c in row.values()))

    technical = [s.key for s in cases if str(rows.get(s.key)).startswith("ERROR:")]
    skipped = [s.key for s in cases if rows.get(s.key) == "NOT_APPLICABLE"]
    passed, blocked = columns[:2]
    result = dict(cells=cells, technical=dict(count=len(technical), ids=technical),
                  not_applicable=dict(count=len(skipped), ids=skipped),
                  false_blocks=measure("PASS", blocked), false_accepts=measure("FAIL", passed),
                  ambiguous_accepted=measure("UNCERTAIN", passed), uncertain="N/A")
    if columns == EXPECTED:
        total = sum(cell["count"] for row in cells.values() for cell in row.values())
        result.update(pass_to_uncertain=measure("PASS", "UNCERTAIN"),
                      fail_to_uncertain=measure("FAIL", "UNCERTAIN"),
                      uncertain=ratio(sum(row["UNCERTAIN"]["count"] for row in cells.values()), total))
    return result


def report(data, observed, reference, *, columns=BINARY):
    cases = list(samples(data))
    results, changed, errors = {}, [], []
    keys = {s.key for s in cases}
    if len(cases) != len(keys) or not keys or set(data["layers"]) != {"writer", "outline"}:
        raise ValueError("Invalid corpus")
    for layer in sorted(set(observed) | set(reference) | set(data["layers"])):
        if layer not in data["layers"]:
            errors.append(f"Unexpected layer {layer}")
            continue
        rows, before = observed.get(layer, {}), reference.get(layer, {})
        for key in sorted((set(rows) | set(before)) - keys):
            errors.append(f"{layer}/{key}: extra case")
        for sample in cases:
            key = sample.key
            old, new = before.get(key), rows.get(key)
            if sample.label not in EXPECTED or old not in BINARY or new not in columns:
                errors.append(f"{layer}/{key}: invalid or missing observation {old} -> {new}")
                continue
            if new != columns[BINARY.index(old)]:
                changed.append(dict(layer=layer, split=sample.split, id=key, expected=sample.label,
                                    before=old, after=new))
            if (columns == EXPECTED and new != sample.label
                    or sample.label != "PASS" and new == columns[0]
                    or sample.label == "FAIL" and new != columns[1]
                    or sample.label == "PASS" and old == "ALLOW" and new != columns[0]):
                errors.append(f"{layer}/{key}: regression {new} for {sample.label}")
        for split in sorted({s.split for s in cases}):
            group = [s for s in cases if s.split == split]
            results[f"{layer}/{split}"] = matrix(group, rows, columns)
    return dict(results=results, changed=changed, errors=errors)


def compare(*, verdicts=False):
    raw = CORPUS.read_bytes()
    data, baseline = json.loads(raw), json.loads(BASELINE.read_bytes())
    if baseline["version"] != data["version"] or baseline["corpus_sha256"] != sha256(raw).hexdigest():
        raise ValueError("Corpus changed. Review the labels and replay the frozen revision separately.")
    reference = baseline["results"]
    result = dict(source=baseline["source"], baseline=report(data, reference, reference)["results"],
                  **report(data, observe(data), reference))
    if verdicts:
        observed = observe(data, lambda s, layer: evaluate(s, layer, semantic=True))
        result["verdicts"] = report(data, observed, reference, columns=EXPECTED)
        result["errors"].extend(result["verdicts"]["errors"])
    return result


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--compare-baseline", action="store_true", required=True)
    parser.add_argument("--verdicts", action="store_true", help="Also compare three-way decisions")
    result = compare(verdicts=parser.parse_args(argv).verdicts)
    print(json.dumps(result, indent=2, sort_keys=True))
    return int(bool(result["errors"]))


if __name__ == "__main__":
    raise SystemExit(main())

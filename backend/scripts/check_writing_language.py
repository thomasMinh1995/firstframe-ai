"""Measure fixed bilingual journeys outside CI. Only --mode live calls local Ollama."""
import argparse
import hashlib
import json
import os
import re
import subprocess
import sys
import tempfile
import time
import unicodedata
from contextlib import ExitStack
from pathlib import Path
from unittest.mock import patch
from uuid import uuid4

ROOT = Path(__file__).resolve().parents[2]
SAMPLES = ROOT / "docs/evaluations/writing-language/cases.json"
MODEL = "qwen2.5:3b"
sys.path.insert(0, str(ROOT / "backend"))
from scripts import qwen_journeys as journeys
from scripts import qwen_profiles as profiles


def cases(holdout=None):
    paragraphs = (ROOT / "README.md").read_text().split("\n\n")
    for source, prefix in [("vi", "Mẹ nhắc muốn ăn vải"), ("en", "Huy’s mother mentions")]:
        yield {"id": f"B0-{source}", "source": source, "target": "en", "route": "diagnostic", "revise_dialogue": False,
                   "idea": next(p for p in paragraphs if p.startswith(prefix))}
    if hashlib.sha256(SAMPLES.read_bytes()).hexdigest() != "c7d1731cd4d054309d6ae934ce8d88e6ff18127d172a188bd2f53da725a2f651":
        raise ValueError("Verify the frozen sample set before continuing")
    samples = json.loads(SAMPLES.read_text())
    for key, sample in samples.items():
        sample["revise_dialogue"] = key != "H1"
    if holdout:
        samples.update(journeys.private_samples(holdout, ROOT))
    for key, sample in samples.items():
        for source in ("vi", "en"):
            for target in ("vi", "en"):
                yield {"id": f"{key}-{source}-{target}", "source": source, "target": target,
                           "route": sample["route"], "idea": sample[source],
                           "revise_dialogue": sample["revise_dialogue"]}


def save(file, data):
    file.write_text(json.dumps(data, ensure_ascii=False, indent=2))


def words(data):
    if isinstance(data, dict):
        for key, value in data.items():
            if key not in {"quote", "source", "decision_quote", "speaker", "expected", "id", "kind"}:
                yield from words(value)
    elif isinstance(data, list):
        for item in data:
            yield from words(item)
    elif isinstance(data, str):
        yield from re.findall(r"[^\W\d_]+", data.casefold())


def hints(output):
    # Descriptive counts for readers, never an acceptance test.
    from app.application.language import EN_WORDS, VI_WORDS
    tokens = list(words(output))
    return {key: sum(w in vocab for w in tokens) for key, vocab in [("vi", VI_WORDS), ("en", EN_WORDS)]}


def chain(error):
    result = []
    while error and len(result) < 5:
        result.append([type(error).__name__, str(error)[:400]])
        error = error.__cause__
    return result


class Capture:
    def __init__(self, report, folder, replay):
        from app.infrastructure.ollama_provider import OllamaProvider, OllamaProviderConfig
        self.report, self.folder, self.replay = report, folder, replay
        self.model = OllamaProvider(OllamaProviderConfig(report["profile_model"]))
        self.metadata = self.model.metadata
        self.local_ollama = self.model.local_ollama

    def local_model_digest(self):
        # Live preflight checks this exact build before starting the journey.
        # Offline captures deliberately make no identity or generation requests.
        return profiles.MODELS[self.metadata.model]

    def request_structured(self, request):
        from app.application.ai_provider import (
            MalformedProviderResponseError,
            ProviderTimeoutError,
            StructuredResult,
        )
        n = len(self.report["steps"])
        if n >= self.report["budget"]:
            self.report["budget_reached"] = True
            raise ProviderTimeoutError("Journey budget reached")
        step = {
            "profile": self.report.get("profile", "v1"),
            "stage": request.stage,
            "prompt": request.prompt_name,
            "variant": request.prompt_variant,
            "instructions": hashlib.sha256(request.instructions.encode()).hexdigest(),
            "schema": request.response_model.__name__,
            "timeout": request.timeout_seconds,
            "schema_sha256": profiles.fingerprint(request.response_model.model_json_schema()),
        }
        self.report["steps"].append(step)
        now = time.monotonic()
        raw = {}
        try:
            if self.report["mode"] == "live":
                from app.infrastructure import ollama_provider
                with patch.object(ollama_provider, "httpx", profiles.AuditedHTTP(self.report, step)):
                    result = self.model.request_structured(request)
            elif self.replay:
                old = json.loads((self.replay / f"step-{n}.json").read_text())
                legacy = self.report.get("legacy_replay") and "schema_sha256" not in old
                if ((old["stage"], old["schema"]) != (request.stage, step["schema"])
                        or (not legacy and old.get("schema_sha256") != step["schema_sha256"])
                        or "output" not in old):
                    raise MalformedProviderResponseError("Replay mismatch or missing output")
                result = StructuredResult(request.response_model.model_validate(old["output"]), "replay")
            else:
                # A deliberately incomplete journey tests accounting for missing stages.
                if request.stage != "reasoning":
                    raise ProviderTimeoutError("Simulated interruption after analysis")
                result = StructuredResult(request.response_model(summary="The author keeps the ending open."), "fake")
            output = result.output.model_dump(mode="json")
            raw.update(output=output, raw=result.raw_output)
            step.update(model=result.model, language_evidence=hints(output))
            return result
        except Exception as error:
            step["error"] = type(error).__name__
            raw.update(error_chain=chain(error), raw=getattr(error, "raw_output", None))
            raise
        finally:
            step["seconds"] = round(time.monotonic() - now, 3)
            save(self.folder / f"step-{n}.json", {**step, **raw, "input": request.input_text,
                                                  "instructions_text": request.instructions})


def uid():
    return str(uuid4())


def unlocked_dialogue(scene, idea):
    """Skip author quotes even when a generated line adds a speaker or changes punctuation."""
    from app.application.revision_review import INLINE_QUOTE

    def words_for_comparison(text):
        text = unicodedata.normalize("NFC", text).casefold()
        return " ".join(re.findall(r"[^\W_]+", text))

    phrases, symbols = [], []
    for match in INLINE_QUOTE.finditer(idea):
        quote = match[0][1:-1]
        if words := words_for_comparison(quote):
            # Match whole words, so “Wait” doesn't lock “Waiter”.
            phrases.append(f" {words} ")
        else:
            symbols.append(quote)

    for block in scene["blocks"]:
        if block["kind"] != "dialogue" or block["text"] in idea:
            continue
        text = block["text"]
        padded = f" {words_for_comparison(text)} "
        if any(phrase in padded for phrase in phrases) or any(symbol in text for symbol in symbols):
            continue
        return block
    return None


class JourneyStopped(RuntimeError):
    """A required application operation did not succeed."""


def journey(client, case, report, folder):
    p = client.post("/api/projects").json()
    base = "/api/projects/" + p["id"]

    def request(path, body=None, method="POST"):
        result = client.request(method, base + path, json=body)
        report["http"].append([method, path, result.status_code])
        if not result.is_success:
            save(folder / "error.json", result.json())
            raise JourneyStopped(f"{method} {path} HTTP {result.status_code}")
        data = result.json()
        report["revisions"].append([path, (body or {}).get("revision"), data.get("revision")])
        return data

    def post(path, **values):
        return request(path, dict(revision=p["revision"], **values))

    def update(**changes):
        fields = ("title", "idea", "constraints", "answers", "draft", "response_language", "revision")
        return request("", {**{key: p[key] for key in fields}, **changes}, "PUT")

    def propose(scene, **options):
        nonlocal p
        rid = uid()
        before = journeys.scenes(p)
        source = p["revision"]
        sid = scene["id"]
        p = post("/screenplay-proposals", request_id=rid, target_scene_id=sid, **options)
        item = p["screenplay_proposals"][-1]
        preview = item.get("preview_scene") or item.get("scene")
        blocks = options.get("block_ids", [])
        ok = (item["status"] == "ready" and item["id"] == rid and item["target_scene_id"] == sid
              and item["source_revision"] == source and journeys.scenes(p) == before
              and item["scope"] == options.get("scope", "scene") and item["block_ids"] == blocks
              and item["dialogue_only"] == bool(blocks) and preview and preview["id"] == sid
              and (not blocks or journeys.dialogue_ok(report, scene, preview, blocks[0])))
        if not ok:
            raise JourneyStopped("Missing or out-of-scope preview")
        p = post(f"/screenplay-proposals/{rid}/apply")
        saved = p["screenplay_proposals"][-1]
        expected = [preview if s["id"] == sid else s for s in before]
        if not (saved["id"] == rid and saved["status"] == "applied" and saved["applied_scene"] == preview
                and saved["applied_revision"] == p["revision"] and journeys.scenes(p) == expected):
            raise JourneyStopped("Preview and applied scene differ")
        review = uid()
        accepted = p["revision"]
        p = post("/screenplay-reviews", request_id=review, target_scene_id=sid)
        ok = (journeys.reviewed(p, review, sid) and journeys.scenes(p) == expected
              and p["screenplay_reviews"][-1]["source_revision"] == accepted)
        report["actions"].append([sid, rid, blocks, review, ok])
        if not ok:
            raise JourneyStopped("Missing current scene review")

    try:
        p = update(idea=case["idea"], response_language=case["target"])
        report["target_saved"] = p["response_language"]
        if (p["idea"], p["response_language"]) != (case["idea"], case["target"]):
            raise JourneyStopped("Source or target changed")
        if case["route"] == "draft":
            rid = uid()
            url = "/draft-runs/" + rid
            post("/draft-runs", request_id=rid)
            run = request(url, method="GET")
            if run["status"] == "needs_input":
                candidate = request(url + "/candidate", method="GET")
                request(url + "/continue", {"candidate_revision": candidate["revision"],
                                                "answers": [""] * len(candidate["project"]["answers"])})
                run = request(url, method="GET")
            candidate = request(url + "/candidate", method="GET")
            save(folder / "draft.json", [run, candidate])
            reviews = [i for i in run["workflow_items"] if i["kind"] in ("plan_review", "review")]
            plan = next((item for item in reviews if item["kind"] == "plan_review"), {})
            report["critic"] = plan.get("status")
            report["review_status"] = [item["status"] for item in reviews]
            report.update(run=run["status"], review_error=run["review_error"],
                          checkpoint=bool(candidate["project"]["draft"]))
            report["checks"]["draft"] = (
                run["target_language"] == case["target"] and journeys.draft_ok(run, candidate)
            )
            if run["status"] != "ready" or run["candidate_revision"] != candidate["revision"]:
                raise JourneyStopped(run.get("error") or run["status"])
            p = post(url + "/adopt", candidate_revision=candidate["revision"])
            report["adopted"] = [candidate["revision"], p["revision"]]
            original = candidate["project"]
            if (journeys.scenes(p) != journeys.scenes(original)
                    or p["screenplay_reviews"] != original["screenplay_reviews"]):
                raise JourneyStopped("Adopted content differs from the candidate")
            report["scene_ids"] = [s["id"] for s in journeys.scenes(p)]
        else:
            p = post("/analyze")
            p = post("/plan")
            generation = p["plan_generations"][-1]
            report.update(checkpoint=bool(generation["draft"]), critic=generation["critic_status"])
            p = post("/scene-outline")
            if case["route"] == "diagnostic":
                vi = case["source"] == "vi"
                scenes = [{"id": uid(), "title": "Bếp" if vi else "Kitchen",
                               "characters": "Huy, Mẹ" if vi else "Huy, Mother",
                               "action": "Huy đặt vải lên bàn. Mẹ thấy vết hằn trên tay cậu và kéo ghế lại gần."
                               if vi else "Huy sets the lychees on the table. His mother notices the marks on his hands and pulls up a chair."}]
                choice = {}
            else:
                p = post("/scene-suggestions", mode="list", request_id=uid())
                proposal = p["scene_proposals"][-1]
                scenes = proposal["scenes"]
                choice = {"scene_proposal_id": proposal["id"]}
            outline = p["scene_outline"]
            p = update(scene_outline={"id": outline["id"], "version": outline["version"], "scenes": scenes}, **choice)
            p = post("/screenplay", request_id=uid())
            if case["route"] == "diagnostic":
                post("/screenplay-proposals", request_id=uid(), target_scene_id=p["screenplay"]["scenes"][0]["id"],
                     instructions="Mẹ mời Huy ngồi ăn vải cùng." if vi else "Mother invites Huy to sit down and share the lychees.")
                return
            report["scene_ids"] = [s["id"] for s in journeys.scenes(p)]
            report["checks"]["outline"] = (
                [s.get("source_scene_id") for s in journeys.scenes(p)] == [s["id"] for s in scenes]
            )
            for scene in journeys.scenes(p):
                propose(scene)
        if case["revise_dialogue"]:
            for scene in p["screenplay"]["scenes"]:
                line = unlocked_dialogue(scene, case["idea"])
                if line:
                    propose(scene, scope="blocks", dialogue_only=True, block_ids=[line["id"]],
                            instructions="Nói ngắn hơn." if case["source"] == "vi" else "Make this line shorter.")
                    report["dialogue"] = "revised"
                    break
            else:
                report["dialogue"] = "none_unlocked"
    finally:
        current = client.get(base).json()
        save(folder / "project.json", current)
        report["checks"]["saved"] = (journeys.scenes(current) == journeys.scenes(p)
                                     and current["revision"] == p["revision"])
        if current.get("plan_generations"):
            last = current["plan_generations"][-1]
            report.update(checkpoint=bool(last["draft"]), critic=last["critic_status"])


def run(case, folder, mode, budget, replay=None, *, bilingual=False, model=MODEL,
        holdout=None, profile="v1"):
    if profile not in ("v1", "v2") or (profile == "v2" and not bilingual):
        raise ValueError("V2 requires the bilingual AI trial")
    if model not in profiles.MODELS:
        raise ValueError("Unregistered model")
    if not 1 <= budget <= 32 or mode not in {"live", "fake", "replay"} or (mode == "replay") != bool(replay):
        raise ValueError("Invalid mode, input directory or call limit")
    if mode == "live" and (folder.resolve().is_relative_to(ROOT) or not (ROOT / ".git").exists()):
        raise ValueError("Use a Git checkout and an external results directory")
    if case not in list(cases(holdout) if holdout else cases()):
        raise ValueError("Use only frozen cases")
    folder.mkdir(mode=0o700, parents=True, exist_ok=False)
    started = time.monotonic()
    report = {
        "id": case["id"],
        "source": case["source"],
        "target": case["target"],
        "route": case["route"],
        "revise_dialogue": case["revise_dialogue"],
        "holdout_sha256": holdout[1] if holdout else None,
        "checks": {},
        "scene_ids": [],
        "actions": [],
        "revisions": [],
        "budget": budget,
        "mode": mode,
        "model": model if mode == "live" else mode,
        "profile_model": model,
        "profile": profile,
        "seed": None,
        "real_calls": 0,
        "steps": [],
        "http": [],
        "critic": None,
        "error": None,
        "checkpoint": False,
        "complete": False,
        "quality": "unscored",
        "seconds_target": None,
        "samples_sha256": hashlib.sha256(SAMPLES.read_bytes()).hexdigest(),
    }
    if replay:
        original = json.loads((replay / "report.json").read_text())
        if (original["id"] != case["id"] or original["samples_sha256"] != report["samples_sha256"]
                or original.get("profile", "v1") != profile
                or original.get("holdout_sha256") != report["holdout_sha256"]
                or original.get("profile_model", original["model"]) != model):
            raise ValueError("Wrong replay case")
        # Pre-profile logs on the original 3B only recorded the Pydantic class name.
        report["legacy_replay"] = "runner_files" not in original and model == MODEL
    if (ROOT / ".git").exists():
        report["sha"] = subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=ROOT, text=True).strip()
    with ExitStack() as stack:
        data = Path(stack.enter_context(tempfile.TemporaryDirectory(prefix="firstframe-language-")))
        stack.enter_context(
            patch.dict(
                os.environ,
                {
                    "AUTH_MODE": "local",
                    "DATASET_DIR": str(data / "dataset"),
                    "FIRSTFRAME_BILINGUAL_AI": "true" if bilingual else "false",
                    "FIRSTFRAME_QWEN_WRITING_V2": "true" if profile == "v2" else "false",
                    "FIRSTFRAME_ENV": "local",
                    "PYTHON_DOTENV_DISABLED": "1",
                    "AI_PROVIDER": "ollama",
                },
                clear=True,
            )
        )
        from fastapi.testclient import TestClient

        from app.api.routes import draft_runs, projects, screenplay_reviews, screenplays
        from app.application import draft_workflow, workflow
        from app.application.project_store import ProjectStore
        from app.main import create_app

        provider = Capture(report, folder, replay)
        providers = [provider] * 4
        report["config"] = draft_workflow.configuration(providers)
        effective = report["config"].get("qwen_writing", {}).get("version", "v1")
        if effective != profile:
            raise ValueError("Requested and effective writing profiles differ")
        if (replay and profile == "v2"
                and original["config"].get("qwen_writing") != report["config"]["qwen_writing"]):
            raise ValueError("Replay writing policy changed")
        report["runner_files"] = profiles.runner_files(__file__, profiles.__file__, journeys.__file__)
        report["runner"] = profiles.fingerprint(report["runner_files"])
        db = data / "projects.sqlite3"
        stack.enter_context(patch.object(projects, "get_project_store", lambda: ProjectStore(db)))
        stack.enter_context(patch.object(draft_workflow, "launch", draft_workflow.execute))
        stack.enter_context(patch.object(draft_runs, "providers", lambda: providers))
        for module, name in [(workflow, "create_provider"), (projects, "get_scene_provider"),
                             (screenplays, "get_screenplay_provider"), (screenplay_reviews, "get_review_provider")]:
            stack.enter_context(patch.object(module, name, lambda: provider))
        trace = projects.trace_step

        def record(stage, *args, **kwargs):
            if stage == "plan_critic_failed" and kwargs.get("error"):
                save(folder / "critic.json", chain(kwargs["error"]))
                report["critic_error"] = type(kwargs["error"]).__name__
            return trace(stage, *args, **kwargs)

        stack.enter_context(patch.object(projects, "trace_step", record))
        try:
            if mode == "live":
                profiles.preflight(report)
            with TestClient(create_app()) as client:
                journey(client, case, report, folder)
            report["complete"] = journeys.complete(report)
        except Exception as error:
            report["error"] = type(error).__name__
            save(folder / "exception.json", chain(error))
            # Only an explicit journey stop or a classified preflight failure is expected.
            if not isinstance(error, JourneyStopped) and not report.get("measurement_error"):
                report["measurement_error"] = "runner_failed"
                raise
        finally:
            report.update(calls=len(report["steps"]), seconds=round(time.monotonic() - started, 3))
            report["artifacts"] = profiles.runner_files(*folder.glob("*.json"))
            save(folder / "report.json", report)
        return report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--mode", required=True, choices=("fake", "replay", "live"))
    parser.add_argument("--model", choices=tuple(profiles.MODELS), default=MODEL)
    parser.add_argument("--profile", choices=("v1", "v2"), default="v1")
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--case", required=True, help="ID, all, diagnostic or matrix")
    parser.add_argument("--holdout", type=Path)
    parser.add_argument("--holdout-sha256")
    parser.add_argument("--max-calls", type=int, required=True, choices=range(1, 33))
    parser.add_argument("--replay", type=Path)
    parser.add_argument("--bilingual", action="store_true", help="Use the trial prompts and language checks")
    args = parser.parse_args()
    if args.out.resolve().is_relative_to(ROOT) or (args.mode == "replay") != bool(args.replay):
        parser.error("Use a new directory outside the repository. Only replay needs --replay.")
    if args.profile == "v2" and not args.bilingual:
        parser.error("V2 requires --bilingual")
    if bool(args.holdout) != bool(args.holdout_sha256):
        parser.error("Holdout requires both path and digest")
    holdout = (args.holdout, args.holdout_sha256) if args.holdout else None
    selected = list(cases(holdout))
    if args.case not in {c["id"] for c in selected} | {"all", "diagnostic", "matrix"}:
        parser.error("Unknown case")
    args.out.mkdir(mode=0o700, parents=True, exist_ok=False)
    for case in selected:
        group = "diagnostic" if case["route"] == "diagnostic" else "matrix"
        if args.case in {"all", group, case["id"]}:
            report = run(case, args.out / case["id"], args.mode, args.max_calls,
                         args.replay / case["id"] if args.replay else None, bilingual=args.bilingual,
                         model=args.model, holdout=holdout, profile=args.profile)
            if report.get("measurement_error"):
                parser.error(f"Measurement stopped: {report['measurement_error']}")
            print(case["id"], flush=True)


if __name__ == "__main__":
    main()

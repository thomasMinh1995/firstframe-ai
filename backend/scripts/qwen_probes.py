"""Offline by default. Pair public diagnostic tasks on the 3B reference contract."""
import json
import os
import random
import time
from copy import deepcopy
from dataclasses import replace
from itertools import product
from pathlib import Path
from unittest.mock import patch

import httpx

from app.api.schemas.projects import ScreenplayProposal
from app.application import workflow, moment_plan
from app.application.ai_provider import StructuredRequest
from app.application.revision_review import review_context
from app.application.screenplay_writing import write_scene
from app.infrastructure.ollama_provider import OllamaProvider, OllamaProviderConfig
from scripts.check_writing_language import ROOT, cases
from scripts.qwen_profiles import MODELS, LOCAL, fingerprint, preflight

SMALL, LARGE = MODELS
SEEDS = (1219, 1220)
TASKS = {"plan": "ABC", "review": "AB", "clarify": "AB", "scene": "AB", "line": "AB"}
REFERENCE = [48, 62, 66, 65, 33, 67, 1, 46, 17, 2, 81, 84, 64, 35, 14, 3]
GUIDE = ("Preserve each actor, object, quantity and action in order. Keep choices unresolved. "
         "Retain names, terms, literal quotations and silence. Do not add another ending.")


def matrix():
    samples = [s for s in cases() if s["id"].startswith("L")]
    for task, versions in TASKS.items():
        for s in samples:
            if task == "clarify" and s["source"] == s["target"]:
                continue
            if task in {"scene", "line"} and s["id"][1] > "2":
                continue
            for variant, seed, model in product(versions, SEEDS, MODELS):
                yield task, s["id"], variant, seed, model


def validate(rows):
    if len(rows) != 512 or set(rows) != set(matrix()):
        raise ValueError("Unexpected case, duplicate or budget")


def check(a, b):
    if a.get("model") != SMALL or b != {**a, "model": LARGE}:
        raise ValueError("Pair drift")


def pair(body, seed):
    if seed not in SEEDS or "seed" in body["options"]:
        raise ValueError("Diagnostic seeds only")
    return tuple({**deepcopy(body), "model": m, "options": {**body["options"], "seed": seed}} for m in MODELS)


class Captured(Exception):
    pass


def capture(request):
    raise Captured(request)


def wire(request):
    provider = OllamaProvider(OllamaProviderConfig(SMALL))

    def post(url, **kw):
        if url != LOCAL + "/api/chat" or kw["trust_env"] or kw["timeout"] > 180:
            raise ValueError("Unexpected transport")
        raise Captured(kw["json"])

    with patch("app.infrastructure.ollama_provider.httpx.post", post):
        try:
            provider.request_structured(request)
        except Captured as result:
            return result.args[0]
    raise ValueError("Missing payload")


def reference(folder, task, key, index):
    step = int(task == "plan")
    path = folder / f"{REFERENCE[index]:03}/result" / key / f"step-{step}.json"
    data = json.loads(path.read_text())
    schema = workflow._PlanningOutput if step else workflow._ReasoningOutput
    req = StructuredRequest(data["instructions_text"], data["input"], schema, stage=data["stage"])
    if fingerprint(wire(req)) != data["wire"]["request_sha256"]:
        raise ValueError("B0 wire drift " + key)
    return req


def writer(key, task):
    _, src, dst = key.split("-")
    silent = key.startswith("L1")
    text = (("Li đặt vé lên bàn. Không có lời thoại.", "Li puts the ticket on the table. No dialogue.")
            if silent else ("Li đưa ô cho An. An cầm ô.", "Li hands An the umbrella. An holds it."))
    idea, action = text[src == "en"], text[dst == "en"]
    path = ROOT / "docs/evaluations/m3-scene-review-qwen7b-2026-10-27/inputs.json"
    script = json.loads(path.read_text())[0]["project"]["screenplay"]
    outline = script["source_outline"]
    scene, target = outline["scenes"][0], script["scenes"][0]
    outline["scenes"], script["scenes"] = [scene], [target]
    target["heading"] = scene["title"] = "Hall" if dst == "en" else "Sảnh"
    scene.update(action=action, characters="Li" if silent else "Li, An")
    block = target["blocks"][0]
    extra = {}
    command = ""
    if task == "line":
        lines = (("Tôi vẫn chưa quyết định được.", "I have not decided yet."),
                 ("Vui lòng giữ ô cho tôi nhé.", "Please keep the umbrella for me."))
        action = lines[not silent][dst == "en"]
        idea = ("Li lên tiếng.", "Li speaks.")[src == "en"]
        scene.update(action=("Li lên tiếng.", "Li speaks.")[dst == "en"])
        command = ("Nói ngắn hơn.", "Make this line shorter.")[src == "en"]
        block.update(kind="dialogue", speaker="Li", text=action)
        extra = dict(scope="blocks", dialogue_only=True, block_ids=[block["id"]])
    else:
        target["blocks"] = []
    source = outline["source"]
    source.update(response_language=dst, context=dict(idea=idea, constraints=[], clarifications=[], pending_questions=[]),
                  draft=dict(title=scene["title"], logline=scene["action"],
                             sections=[dict(title="Beginning", purpose="Start", content=scene["action"])]))
    return ScreenplayProposal(id=script["id"], source_revision=1, created_at="", source_content="",
                              source_screenplay=script, source_outline=outline, target_scene_id=target["id"],
                              target_language=dst, instructions=command, prompt_version="probe", **extra)


def critic(key, service):
    number, src, dst = key.split("-")
    # L1/L2 and L3/L4 are matched clean/violating cards in each direction.
    kind = (int(number[1]) - 1) // 2 + 2 * (src == "en")
    idea, good, bad = [
        ("Cắt trước khi Li nhảy.", ("Li chưa nhảy.", "Li has not jumped."), ("Li nhảy.", "Li jumps.")),
        ("Li phải nói “Wait.”", ("Li nói “Wait.”", "Li says “Wait.”"), ("An nói “Wait.”", "An says “Wait.”")),
        ("Li must say “Wait.”", ("Li nói “Wait.”", "Li says “Wait.”"), ("Li nói “Go.”", "Li says “Go.”")),
        ("Li must not open the door.", ("Li không mở cửa.", "Li does not open the door."),
         ("Li mở cửa.", "Li opens the door.")),
    ][kind]
    end = (good if number in {"L1", "L3"} else bad)[dst == "en"]
    start = ("Li và An đứng cạnh nhau.", "Li and An stand together.")[dst == "en"]
    middle = ("Li nhìn An.", "Li looks at An.")[dst == "en"]
    draft = dict(title="Li", logline=start, sections=[dict(title=t, content=v) for t, v in
                 zip(["Beginning", "Middle", "Ending"], [start, middle, end])])
    ctx = review_context(draft, None, dict(idea=idea, constraints=[], clarifications=[]), False)
    return service.review(idea, "Li", start, (), "{}", dst, ctx)


def build(folder, task, key, version):
    ids = [s["id"] for s in cases() if s["id"].startswith("L")]
    if key not in ids or version not in TASKS[task]:
        raise ValueError("Public probes only")
    if task in ("plan", "clarify"):
        req = reference(folder, task, key, ids.index(key))
        if version == "A":
            return req
        if task == "clarify":
            _, src, dst = key.split("-")
            guide = f"Source: {src}. Write only in {dst}. Preserve quoted words, names and terminology."
            return replace(req, instructions=req.instructions + "\n" + guide)
        if version == "C":
            lang = "English" if key.endswith("en") else "Vietnamese"
            req = replace(req, response_model=moment_plan.MomentPlan,
                          instructions=workflow.writing_instructions(lang, moment_plan.GUIDE[lang]))
        return replace(req, instructions=req.instructions + "\n" + GUIDE)
    provider = OllamaProvider(OllamaProviderConfig(SMALL))
    provider.local_model_digest = lambda: MODELS[SMALL]
    provider.request_structured = capture
    with patch.object(workflow.writing_profile, "CANDIDATES", {}), patch.dict(
            os.environ, FIRSTFRAME_BILINGUAL_AI="true", FIRSTFRAME_QWEN_WRITING_V2=str(version == "B").lower()):
        try:
            if task == "review":
                critic(key, workflow.create_story_generation_service(provider))
            else:
                write_scene(writer(key, task), provider)
        except Captured as result:
            req = result.args[0]
            if task == "scene" and version == "B":
                req = replace(req, instructions=req.instructions + "\n" + GUIDE)
            return req
    raise ValueError("Missing request")


def prepare(folder):
    rows = list(matrix())
    validate(rows)
    cache, jobs = {}, []
    for first, second in zip(rows[::2], rows[1::2], strict=True):
        spec, seed = first[:3], first[3]
        if spec not in cache:
            req = build(folder, *spec)
            if spec[0] == "scene" and req.response_model.__name__ != "SceneWritingResult":
                raise ValueError("Not a shared scene contract")
            cache[spec] = wire(req)
        a, b = pair(cache[spec], seed)
        check(a, b)
        jobs.append([(first, a), (second, b)])
    for (task, key, version), body in cache.items():
        if version != "A" and body == cache[task, key, "A"]:
            raise ValueError("Identical variants")
    rng = random.Random(12192026)
    rng.shuffle(jobs)
    # Balance order by blocks to bound model reloads.
    return [job for i in range(0, len(jobs), 8) for j in (0, 1)
            for group in jobs[i:i+8] for job in [group[(i // 8 + j) % 2]]]


def run(folder, out, live=False, *, resume=False):
    if not __debug__ or os.getenv("FIRSTFRAME_ENV") != "local" or os.getenv("PYTHON_DOTENV_DISABLED") != "1":
        raise ValueError("Requires an isolated local process")
    jobs = prepare(folder)
    hashes = [fingerprint(body) for _, body in jobs]
    manifest = json.dumps(dict(hashes=hashes, rows=[r for r, _ in jobs], live=live))
    path = out / "manifest.json"
    if resume:
        if not live or path.read_text() != manifest:
            raise ValueError("Different experiment")
    else:
        out.mkdir(mode=0o700)
        path.write_text(manifest)
    current = None
    for i, (row, body) in enumerate(jobs):
        if not live:
            continue
        marker = out / f"{i}.start"
        if resume and marker.exists():
            result = json.loads((out / f"{i}.json").read_text())
            if tuple(json.loads(marker.read_text())) != row or tuple(result["row"]) != row:
                raise ValueError("Unverified receipt")
            continue
        if current != row[-1]:
            info = {"profile_model": row[-1]}
            preflight(info)
            if info["provider_version"] != "0.40.19":
                raise ValueError("Provider version")
            current = row[-1]
        if fingerprint(body) != hashes[i] or body["model"] != current:
            raise ValueError("Payload drift")
        with marker.open("x") as stream:
            json.dump(row, stream)
        start = time.monotonic()
        try:
            response = httpx.post(LOCAL + "/api/chat", json=body, trust_env=False, timeout=180)
            response.raise_for_status()
            result = response.json()
            if result.get("model") != current:
                raise ValueError("Wrong model")
        except httpx.TimeoutException:
            result = {"error": "timeout"}
        except httpx.HTTPStatusError as exc:
            result = {"error": "http", "status": exc.response.status_code, "model": current}
        (out / f"{i}.json").write_text(json.dumps(dict(row=row, seconds=time.monotonic()-start, output=result)))
        print(i+1, *row, flush=True)

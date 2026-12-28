"""SI-03-only HTTP fixture: fake providers, fresh stores, no outbound HTTP."""
import asyncio
import hashlib
import json
import os
from pathlib import Path
import sys
import tempfile
import threading
import time

backend = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(backend), str(backend / "tests")]
data = Path(tempfile.mkdtemp(prefix="firstframe-si03-"))
os.environ["PYTHON_DOTENV_DISABLED"] = "1"
os.environ["AUTH_MODE"] = "local"
os.environ["CORS_ORIGINS"] = "http://127.0.0.1:3055"
os.environ["DATASET_DIR"] = str(data / "datasets")

import httpx
from fastapi import Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.testclient import TestClient
from app.main import create_app
from app.api.routes import draft_runs, projects, scene_sketches, screenplays, screenplay_reviews
from app.application import workflow
from app.application.ai_provider import MalformedProviderResponseError, ProviderTimeoutError
from app.application.project_store import ProjectStore
from app.application.stream_operations import StreamOperations
from test_generate_workflow import FakeProvider
from test_plan_recovery import ready
from test_projects import payload, start_project
from test_scene_suggestions import SceneProvider
from test_screenplays import block, edit, prepare, start
from test_screenplay_writing import WritingProvider
from test_screenplay_review import ReviewProvider


def no_network(*args, **kwargs):
    raise AssertionError("SI-03 fixture forbids outbound HTTP and real providers")


httpx.HTTPTransport.handle_request = no_network
scene_sketches.get_image_provider = no_network


class TimedOperations(StreamOperations):
    def save_assistant(self, request_id, worker, change, status):
        result = super().save_assistant(request_id, worker, change, status)
        if status == "completed" and self.project_id in cases:
            cases[self.project_id].commit_ms = cases[self.project_id].ms()
        return result


class TimedProjects(ProjectStore):
    def stream_operations(self, project_id, *, owner_uid):
        return TimedOperations(self, project_id, owner_uid)

    def update(self, project_id, change):
        result = super().update(project_id, change)
        c = cases.get(project_id)
        if c and c.mode in {"feedback", "writing"}:
            key = "screenplay_reviews" if c.mode == "feedback" else "screenplay_proposals"
            if result.get(key) and result[key][-1]["status"] == "ready":
                c.commit_ms = c.ms()
        return result


class TimedDrafts(draft_runs.DraftRunStore):
    def change(self, project_id, run_id, fn, **kwargs):
        result = super().change(project_id, run_id, fn, **kwargs)
        c = cases.get(project_id)
        if c and c.commit_ms is None and result["candidate"].get("draft"):
            c.commit_ms = c.ms()
        return result


projects.get_project_store = lambda: TimedProjects(data / "projects.sqlite3")
draft_runs.store = lambda: TimedDrafts(data / "projects.sqlite3")
app = create_app()
app.add_middleware(CORSMiddleware, allow_origins=["http://127.0.0.1:3055"], allow_methods=["*"], allow_headers=["*"])
cases = {}
active = None


class Provider:
    def __init__(self, case, delegate, kind):
        self.case, self.delegate, self.kind = case, delegate, kind
        self.metadata = delegate.metadata

    def request_structured(self, request):
        c = self.case
        if not c.armed:
            return self.delegate.request_structured(request)
        key = hashlib.sha256((request.stage + request.input_text + request.instructions).encode()).hexdigest()
        index = sum(row["kind"] == self.kind for row in c.calls)
        c.calls.append({"kind": self.kind, "stage": request.stage, "key": key})
        gate = "critic" if self.kind == "text" and request.stage == "evaluation" else (
            "outline" if self.kind == "outline" else f"scene:{index}" if self.kind == "writer" else "review" if self.kind == "reviewer" else None)
        if c.hold_analysis and self.kind == "text" and index == 0:
            gate = "analysis"
        if c.lychees and request.stage == "planning":
            gate = "planning"
        if request.stage == "planning" and c.fault.startswith("planner_"):
            error = MalformedProviderResponseError if c.fault == "planner_json" else ProviderTimeoutError
            raise error("fake planner failure")
        hold_writer = c.mode == "writing" and c.fault == "hold_writer" and self.kind == "writer"
        if gate and (c.mode == "draft" or gate == "critic" or hold_writer):
            c.waiting = gate
            c.events.append({"kind": "waiting", "gate": gate, "ms": c.ms()})
            if not c.gates.setdefault(gate, threading.Event()).wait(90):
                raise ProviderTimeoutError("fixture gate deadline")
            c.waiting = None
            if gate == "critic" and c.fault.startswith("critic_"):
                error = MalformedProviderResponseError if c.fault == "critic_json" else ProviderTimeoutError
                raise error("fake critic failure")
            if gate == "outline" and c.fault == "outline_rejected":
                from app.application.ai_provider import StructuredResult

                return StructuredResult(request.response_model(closing_speaker="Mẹ", scenes=[
                    dict(title="Đường về", characters="Huy", action="Huy dắt xe về nhà."),
                    dict(title="Bếp", characters="Huy", action="Huy đặt túi lên bàn. Mẹ kéo ghế."),
                ]), model="scenes")
            if gate == "scene:1" and c.fault == "scene_unknown":
                raise ProviderTimeoutError("fake unknown second scene outcome")
        result = self.delegate.request_structured(request)
        if request.stage == "reasoning" and c.mode == "draft":
            result.output.missing_information = []
        if request.stage == "planning":
            result.output.story_plan.working_title.title = "Vải đầu mùa" if c.lychees else "Story plan SI-03"
            if c.lychees and c.fault == "pending_turn":
                story = result.output.story_plan
                story.middle.escalation = "Huy xuống xe, kéo hai quai túi sát vào giữa ghi đông."
                story.middle.turning_point = None
                story.ending.resolution = "Mẹ thấy vết hằn, kéo ghế bên cạnh mình và nói “Ngồi xuống ăn với mẹ đi.”"
                story.ending.final_image = None
        if c.lychees and self.kind == "outline":
            for scene in result.output.scenes:
                scene.title = "Bếp nhà Huy"
                scene.action = "Huy đặt túi lên bàn. Mẹ kéo ghế."
                scene.purpose = "Mẹ muốn Huy ở lại."
        if c.lychees and self.kind == "writer":
            scene = result.output.scene
            scene.heading = "NỘI. BẾP NHÀ HUY – TRƯA"
            action, line = scene.blocks
            action.text = "Mẹ kéo ghế bên cạnh mình." if index else "Huy đặt túi lên bàn."
            line.speaker = "Mẹ"
            line.text = "Ngồi xuống ăn với mẹ đi." if index else "Mẹ cảm ơn con đã đi mua vải."
        return result


class Case:
    def __init__(self, body):
        self.lychees = body.get("sample") == "lychees" and body.get("mode") == "draft"
        self.mode = body.get("mode", "plan")
        self.fault = body.get("fault", "")
        self.hold_analysis = self.lychees and body.get("holdAnalysis", False)
        self.transport = body.get("transport", "normal")
        self.armed = False
        self.calls, self.events, self.gates = [], [], {}
        self.waiting = None
        self.commit_ms = None
        self.writer_posts = 0
        self.writer_times = {}
        self.started = time.perf_counter()
        scenes = SceneProvider()
        scenes.count = body.get("scenes", 2)
        self.providers = [Provider(self, p, kind) for p, kind in zip(
            [FakeProvider(), scenes, WritingProvider(), ReviewProvider()], ["text", "outline", "writer", "reviewer"])]

    def ms(self):
        return round((time.perf_counter() - self.started) * 1000, 3)


workflow.create_provider = lambda: active.providers[0]
projects.create_provider = lambda: active.providers[0]
projects.get_scene_provider = lambda: active.providers[1]
screenplays.get_screenplay_provider = lambda: active.providers[2]
screenplay_reviews.get_review_provider = lambda: active.providers[3]
draft_runs.providers = lambda: active.providers
save_project = projects.save_project


def save_with_trace(project, stage="saving", *, stream=None, assistant=None):
    result = save_project(project, stage, stream=stream, assistant=assistant)
    c = cases.get(project.id)
    if c:
        if stage == "plan_checkpoint":
            c.commit_ms = c.ms()
        c.events.append({"kind": stage, "revision": result.revision, "ms": c.ms()})
    return result


projects.save_project = save_with_trace


@app.post("/_fixture/new")
async def new_case(request: Request):
    global active
    body = await request.json()
    active = c = Case(body)
    client = TestClient(app)
    if c.mode in {"writing", "feedback"}:
        p = start(client, prepare(client)).json()
        update = edit(p)
        update["screenplay"]["scenes"][0]["blocks"] = [block(text="Con gái nhìn thư, chưa mở.")]
        p = client.put(f"/api/projects/{p['id']}", json=update).json()
    else:
        p = start_project(client) if c.mode == "draft" else ready(client, body.get("existing", True))
    if c.lychees:
        update = payload(p)
        update.update(title="Vải đầu mùa", constraints=[], idea=(
            "Mẹ nhắc muốn ăn vải đầu mùa. Huy đạp xe đi mua. Hai túi vải kéo lệch ghi đông nên cậu dắt xe về. "
            "Huy đặt túi lên bàn, vết hằn của quai túi vẫn còn trên tay. Mẹ kéo ghế bên cạnh mình."))
        if c.fault == "outline_rejected":
            update["constraints"] = ["Đúng hai cảnh.", "Câu cuối do mẹ nói “Ngồi xuống ăn với mẹ đi.” Cắt ngay sau câu này."]
        if c.fault == "pending_turn":
            update["idea"] = (
                "Mẹ muốn ăn vải đầu mùa. Trên đường về, Huy đạp xe, hai túi vải treo hai bên tay lái. "
                "Một túi trượt ra ngoài, ghi đông lệch hẳn sang trái. Huy bóp phanh, chống chân xuống đất. "
                "Thay vì đạp tiếp, Huy xuống xe, kéo hai quai túi sát vào giữa ghi đông. Huy dắt xe đi bộ, "
                "bánh trước lăn thẳng, hai túi nằm yên. Vào bếp, Huy đặt hai túi lên bàn rồi xoa vết hằn đỏ trên tay. "
                "Mẹ thấy vết hằn, kéo ghế bên cạnh mình và nói “Ngồi xuống ăn với mẹ đi.”")
            update["constraints"] = [
                "Thời lượng mục tiêu: 120 giây.",
                "Phim ngắn 120 giây, đúng hai cảnh, chỉ có Huy và mẹ. Cảnh một trên đường về, giữ trọn chuyển biến "
                "từ đạp xe sang dắt xe và kết quả bánh xe lăn thẳng. Cảnh hai trong bếp, Huy đặt vải lên bàn trước "
                "khi mẹ kéo ghế. Câu thoại duy nhất do mẹ nói nguyên văn “Ngồi xuống ăn với mẹ đi.” Cắt ngay sau "
                "câu này, trước khi Huy đáp. Không thuyết minh.",
            ]
        response = client.put(f"/api/projects/{p['id']}", json=update)
        response.raise_for_status()
        p = response.json()
    c.project_id, c.original = p["id"], p
    cases[p["id"]] = c
    c.armed = True
    return {"fixture": True, "project": p}


@app.get("/_fixture/{project_id}/clock")
def clock(project_id: str):
    c = cases[project_id]
    return {"now_ms": c.ms(), "commit_ms": c.commit_ms, "calls": len(c.calls),
            "writer_posts": c.writer_posts, **c.writer_times}


@app.get("/_fixture/{project_id}")
def state(project_id: str):
    c = cases[project_id]
    runs = draft_runs.store().rows(project_id)
    return {"fixture": True, "waiting": c.waiting, "calls": c.calls, "events": c.events,
            "original": c.original, "project": projects.load_project(project_id).model_dump(mode="json"),
            "run": draft_runs.brief(runs[0]) if runs else None,
            "candidate": draft_runs.candidate_response(runs[0]) if runs else None}


@app.post("/_fixture/{project_id}/release")
async def release(project_id: str, request: Request):
    c = cases[project_id]
    body = await request.json()
    gates = list(c.gates) if body.get("all") else [body["gate"]]
    for gate in gates:
        c.gates.setdefault(gate, threading.Event()).set()
    if body.get("all"):
        for gate in ["analysis", "planning", "critic", "outline", "review", *(f"scene:{i}" for i in range(6))]:
            c.gates.setdefault(gate, threading.Event()).set()
    return {"fixture": True}


class TransportFixture:
    """Cut only the client stream after its checkpoint, or inject fixture heartbeats."""
    def __init__(self, app):
        self.app = app

    async def __call__(self, scope, receive, send):
        path = scope.get("path", "")
        if scope.get("method") == "POST" and path.endswith("/screenplay-proposals/stream"):
            case = cases.get(path.split("/")[-3])
            if case and case.mode == "writing":
                case.writer_posts += 1
                started = case.ms()
                # Relative to ASGI ingress, never subtract an absolute browser timestamp.
                pending = bytearray()

                async def observe(message):
                    if message["type"] == "http.response.body" and "serverFirst" not in case.writer_times:
                        pending.extend(message.get("body", b""))
                        while b"\n" in pending:
                            line, _, rest = pending.partition(b"\n")
                            pending[:] = rest
                            if not line.strip():
                                continue
                            kind = json.loads(line)["type"]
                            if kind == "meta":
                                case.writer_times["serverMeta"] = case.ms() - started
                            elif kind != "heartbeat":
                                case.writer_times["serverFirst"] = case.ms() - started
                                break
                    await send(message)

                return await self.app(scope, receive, observe)
        c = next((c for pid, c in cases.items() if path == f"/api/projects/{pid}/plan/stream"), None)
        if not c:
            return await self.app(scope, receive, send)
        ended, ticker = False, None

        async def heartbeat():
            while True:
                await asyncio.sleep(0.1)
                if ended:
                    return
                await send({"type": "http.response.body", "body": b"\n", "more_body": True})

        async def forward(message):
            nonlocal ended, ticker
            if ended:
                return
            if message["type"] == "http.response.start" and c.transport == "heartbeat":
                await send(message)
                ticker = asyncio.create_task(heartbeat())
                return
            if message["type"] == "http.response.body":
                body = message.get("body", b"")
                if c.transport == "truncate" and b'"type": "checkpoint"' in body:
                    ended = True
                    c.events.append({"kind": "transport_eof", "ms": c.ms()})
                    await send({**message, "more_body": False})
                    return
                if not message.get("more_body", False):
                    ended = True
                    if ticker:
                        ticker.cancel()
            await send(message)

        try:
            await self.app(scope, receive, forward)
        finally:
            if ticker:
                ticker.cancel()


application = TransportFixture(app)
if __name__ == "__main__":
    import uvicorn
    print(f"SI03_FIXTURE_DATA={data}", flush=True)
    uvicorn.run(application, host="127.0.0.1", port=8055, log_level="warning")

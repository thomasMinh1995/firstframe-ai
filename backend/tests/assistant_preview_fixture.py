"""Local only. Hold the writer after complete blocks but before the closing JSON delimiter."""
import os
from threading import Event

import uvicorn
from ui_workspace_fixture import app, directory, provider, scoped_writing, state, writing_provider as writer

from app.api.schemas.screenplays import BlockRevisionResult
from app.application.ai_provider import ContentDelta, ProviderTimeoutError

for flag in ("FIRSTFRAME_ASSISTANT_STREAM_V2", "FIRSTFRAME_SCREENPLAY_PREVIEW",
             "FIRSTFRAME_STREAM_BLOCKS", "FIRSTFRAME_STRUCTURED_STREAM"):
    os.environ[flag] = "true"

line = "Ngồi xuống ăn với mẹ đi."
writer.output.scene.heading = "NỘI. BẾP NHÀ HUY – TRƯA"
writer.output.scene.blocks[0].text = "Mẹ kéo ghế bên cạnh mình."
writer.output.scene.blocks[1].speaker = "MẸ"
writer.output.scene.blocks[1].text = line
finish = Event()
state["preview_fixture"] = directory.name


@app.post("/__test/preview")
def arm(mode: str):
    if mode == "finish":
        finish.set()
    else:
        os.environ["FIRSTFRAME_ASSISTANT_STREAM_V2"] = "false" if mode in {"v1", "timed-v1"} else "true"
        os.environ["FIRSTFRAME_STREAM_CANCEL"] = "false" if mode == "preview-only" else "true"
        provider.release_stage.clear()
        finish.clear()
        state.update(preview_mode=mode, held_preview=False)
    return {"ok": True}


def response(request):
    result = scoped_writing(request)
    if request.response_model is BlockRevisionResult:
        result.output.replacements[0].replacement.text = line
    return result


def pause():
    state["held_preview"] = True
    try:
        if state["preview_mode"] in {"timed", "timed-v1"}:
            provider.release_stage.wait(0.65)
            return
        if not provider.release_stage.wait(60) or state["preview_mode"] == "error":
            raise ProviderTimeoutError("Held writer")
    finally:
        state["held_preview"] = False


def synchronous(request):
    result = response(request)
    pause()
    return result


def stream(request):
    if state["preview_mode"] == "duplicate":
        response(request)  # Fault injection: an extra writer call behind a single browser POST.
    result = response(request)
    head, end, tail = result.output.model_dump_json().rpartition("]")
    if state["preview_mode"] == "split":
        start, first, rest = head.partition(result.output.scene.blocks[0].model_dump_json())
        assert first
        yield ContentDelta(start + first)
        pause()
        yield ContentDelta(rest)
        if not finish.wait(30):
            raise ProviderTimeoutError("Waiting after second block")
    else:
        yield ContentDelta(head)
        pause()
    if state["preview_mode"] == "revoke":
        yield ContentDelta("!")
        if not finish.wait(30):
            raise ProviderTimeoutError("Waiting after revocation")
    else:
        yield ContentDelta(end + tail)
    return result


writer.supports_stream = lambda request: state.get("preview_mode") != "legacy"
writer.request_structured = synchronous
writer.stream_structured = stream

if __name__ == "__main__":
    uvicorn.run(app, host="127.0.0.1", port=8034)

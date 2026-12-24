"""Bounded, provisional Writer output. The worker never waits for the HTTP reader."""
import asyncio
from collections import deque
from collections.abc import Callable
from threading import Lock
from typing import Any

from app.application.stream_blocks import Emit

Frame = dict[str, Any]
BLOCK = "block_completed"
DROP = "preview_invalidated"


class WriterPreview:
    def __init__(self, meta: Frame, current: Callable[[], tuple[int, bool]]) -> None:
        self.meta, self.current = meta, current
        self.loop = asyncio.get_running_loop()
        self.ready = asyncio.Event()
        self.lock = Lock()
        self.decided = self.enabled = False
        self.dropped = False  # Producer only.
        self.revoked = False  # Consumer only.
        self.target = {k: meta[k] for k in ("scene_id", "scope", "source_revision")}

    def offer(self, publish: Callable[[Frame], None] | None, supported: bool) -> Emit | None:
        with self.lock:
            if self.decided:
                return None
            self.decided = True
            self.enabled = supported
            if supported:
                self.meta["capabilities"].append("preview")
            self.loop.call_soon_threadsafe(self.ready.set)
        if supported and publish:
            return lambda item: publish({"type": BLOCK, **item} if item else {"type": DROP})
        return None

    async def negotiate(self) -> None:
        try:
            await asyncio.wait_for(self.ready.wait(), 5)
        except TimeoutError:
            # Freeze the downgrade before sending meta, even if prompt preparation is slow.
            self.offer(None, False)

    def enqueue(self, events: deque[Frame], event: Frame) -> bool:
        if not self.dropped and len(events) == events.maxlen:
            # Coalesce progress, preserving committed checkpoints and terminals.
            keep = [e for e in events if e["type"] not in ("progress", BLOCK, DROP)]
            events.clear()
            events.extend(keep)
            events.append({"type": DROP})
            self.dropped = True
        return not self.dropped or event["type"] not in (BLOCK, DROP)

    def deliver(self, event: Frame) -> list[Frame]:
        """Recheck after backpressure, just before assigning sequence numbers."""
        kind = event["type"]
        if kind == BLOCK and self.revoked:
            return []
        valid = False
        if kind in (BLOCK, "result", "heartbeat"):
            try:
                revision, valid = self.current()
                if kind == "result":
                    project = event["project"]
                    if revision != project["revision"]:
                        raise ValueError("Newer project")
                    valid = valid and self.meta["request_id"] in project["applicable_screenplay_proposal_ids"]
            except Exception:  # noqa: BLE001 - never forward content after a failed access check
                valid = False
                if kind == "result":
                    event = {"type": "error", "code": "request_failed"}
        if kind == BLOCK and valid:
            return [{**event, **self.target}]
        frames = []
        if not valid and not self.revoked:
            self.revoked = True
            frames.append({"type": DROP, **self.target})
        if kind not in (BLOCK, DROP, "heartbeat"):
            frames.append(event)
        return frames

"""Read the single array in a direct Writer answer. Only the final result can be saved."""
import json
import os
from collections.abc import Callable
from contextlib import suppress
from typing import Any

from pydantic import BaseModel

from app.api.schemas.screenplays import (
    BlockReplacement,
    BlockRevisionResult,
    SceneWritingResult,
    ScriptScene,
    WrittenAction,
    WrittenDialogue,
)
from app.application import ai_provider as ai
from app.application.stream_control import request_streamed, request_with_cancellation

# Up to 12 bytes per escaped code point. A replacement contains two 10,200-character
# blocks. Leave room for escaped field names, IDs, whitespace and a 500-character heading.
ENVELOPE = 8192
BLOCK = 128 * 1024
Emit = Callable[[dict[str, Any] | None], None]
Offer = Callable[[bool], Emit | None]


def _unique(pairs: list[tuple[str, Any]]) -> dict[str, Any]:
    obj = dict(pairs)
    if len(obj) != len(pairs):
        raise ValueError("Duplicate key")
    return obj


def _object(data: bytes | bytearray) -> dict[str, Any]:
    value = json.loads(data.decode("utf-8"), object_pairs_hook=_unique)
    if not isinstance(value, dict):
        raise TypeError("Expected object")
    return value


class BlockReader:
    """Keep one unfinished item and a bounded set of typed items for final comparison."""

    def __init__(self, scene: ScriptScene, ids: list[str], emit: Emit, *,
                 dialogue_only: bool = False, speakers: dict[str, str] | None = None):
        self.emit, self.dialogue_only, self.speakers = emit, dialogue_only, speakers or {}
        self.remaining = {b.id: b for b in scene.blocks if b.id in ids}
        self.scoped = bool(ids)
        self.active = len(self.remaining) == len(ids) <= 20
        self.limit = 200_000
        self.size = 0
        if ids:
            self.size = len(scene.heading) + sum(
                len(b.text) + len(b.speaker) for b in scene.blocks if b.id not in self.remaining
            )
        self.budget = (2 * BLOCK * len(ids) if ids else 12 * self.limit + 256_000) + ENVELOPE
        self.items: list[BlockReplacement | WrittenAction | WrittenDialogue] = []
        self.state, self.depth = "prefix", 0
        self.quoted = self.escaped = False
        self.buf = bytearray()
        self.prefix = b""

    def invalidate(self) -> None:
        if self.active:
            self.active = False
            self.buf.clear()
            if self.items:
                self.items.clear()
                self.emit(None)

    def feed(self, chunk: str | bytes) -> None:
        if not self.active:
            return
        try:
            if len(chunk) > self.budget:
                raise ValueError
            data = chunk.encode() if isinstance(chunk, str) else chunk
            self.budget -= len(data)
            if self.budget < 0:
                raise ValueError
        except ValueError:
            self.invalidate()
            return
        for byte in data:
            try:
                event = self._step(byte)
            except (ValueError, TypeError, RecursionError):
                self.invalidate()
                return
            if event is not None:
                self.emit(event)

    def _step(self, byte: int) -> dict[str, Any] | None:
        if self.state in ("value", "separator"):
            if byte in b" \t\r\n":
                return None
            if self.state == "separator":
                if byte == ord(","):
                    self.state = "value"
                elif byte == ord("]"):
                    self.state = "suffix"
                    self.buf.extend(self.prefix + b"]")
                else:
                    raise ValueError
                return None
            if byte != ord("{"):
                raise ValueError
            self.state = "item"

        self.buf.append(byte)
        limit = BLOCK * (2 if self.scoped else 1) if self.state == "item" else ENVELOPE
        if len(self.buf) > limit:
            raise ValueError
        if self.state == "suffix":
            return None
        if self.quoted:
            if self.escaped:
                self.escaped = False
            elif byte == ord("\\"):
                self.escaped = True
            elif byte == ord('"'):
                self.quoted = False
        elif byte == ord('"'):
            self.quoted = True
        elif byte == ord("["):
            if self.state != "prefix":
                raise ValueError
            # Both schemas contain exactly one array. Validate its path before emitting
            # anything, including when heading follows blocks in the actual document.
            self.prefix = bytes(self.buf)
            header = self.prefix + (b"]}" if self.scoped else b"]}}")
            self.limit -= len(self._heading(header, partial=True))
            self.buf.clear()
            self.state, self.depth = "value", 0
        elif byte == ord("{"):
            self.depth += 1
            if self.depth > 2:
                raise ValueError
        elif byte == ord("}"):
            self.depth -= 1
            if self.state == "item" and not self.depth:
                event = self._item(_object(self.buf))
                self.buf.clear()
                self.state = "separator"
                return event
        return None

    def _heading(self, data: bytes | bytearray, *, partial: bool = False) -> str:
        obj = _object(data)
        if self.scoped:
            if obj != {"replacements": []}:
                raise ValueError
            return ""
        scene = obj.get("scene")
        if set(obj) != {"scene"} or not isinstance(scene, dict) or scene.get("blocks") != []:
            raise ValueError
        if partial and set(scene) == {"blocks"}:
            return ""
        heading = scene.get("heading")
        if set(scene) != {"blocks", "heading"} or not isinstance(heading, str):
            raise ValueError
        if not heading.strip() or len(heading) > 500:
            raise ValueError
        heading.encode()
        return heading

    def _item(self, raw: dict[str, Any]) -> dict[str, Any]:
        event: dict[str, Any] = {"index": len(self.items)}
        if self.scoped:
            change = BlockReplacement.model_validate(raw)
            old = self.remaining.pop(change.block_id, None)
            if not old or change.expected.model_dump() != old.model_dump(exclude={"id"}):
                raise ValueError
            raw = change.replacement.model_dump()
            if self.dialogue_only and (old.kind != "dialogue" or raw["kind"] != old.kind
                                       or raw["speaker"] != old.speaker):
                raise ValueError
            speaker = self.speakers.get(old.id)
            if speaker is not None and (raw["kind"] != "dialogue" or raw["speaker"] != speaker):
                raise ValueError
            event["block_id"] = old.id
        block = (WrittenAction if raw.get("kind") == "action" else WrittenDialogue).model_validate(raw)
        if not block.text.strip() or (block.kind == "dialogue" and not block.speaker.strip()):
            raise ValueError
        self.size += len(block.text) + len(block.speaker)
        if len(self.items) >= 200 or self.size > self.limit:
            raise ValueError
        self.items.append(change if self.scoped else block)
        event["block"] = block.model_dump()
        return event

    def finish(self, output: BaseModel) -> bool:
        if not self.active:
            return False
        try:
            if self.state != "suffix" or self.remaining:
                raise ValueError
            heading = self._heading(self.buf)
            if self.scoped:
                if not isinstance(output, BlockRevisionResult) or self.items != output.replacements:
                    raise ValueError
            elif (not isinstance(output, SceneWritingResult) or output.scene.heading != heading
                  or self.items != output.scene.blocks or self.size + len(heading) > 200_000):
                raise ValueError
        except (ValueError, TypeError, RecursionError):
            self.invalidate()
            return False
        self.active = False
        return True


def request_blocks(provider: ai.StructuredProvider, request: ai.StructuredRequest, scene: ScriptScene,
                   ids: list[str], emit: Emit, *, dialogue_only: bool = False,
                   speakers: dict[str, str] | None = None) -> ai.StructuredResult:
    """None retracts earlier blocks. Never replace the provider result or retry a call."""
    model = BlockRevisionResult if ids else SceneWritingResult
    if request.response_model is not model or os.getenv("FIRSTFRAME_STREAM_BLOCKS") != "true":
        return request_with_cancellation(provider, request)
    reader = BlockReader(scene, ids, emit, dialogue_only=dialogue_only, speakers=speakers)
    try:
        result = request_streamed(provider, request, reader.feed)
    except Exception:
        # A broken consumer must not mask cancellation or leak its own failure on retraction.
        with suppress(Exception):
            reader.invalidate()
        raise
    with suppress(Exception):
        reader.finish(result.output)
        return result
    raise ai.ProviderRequestError("Could not retract temporary blocks")

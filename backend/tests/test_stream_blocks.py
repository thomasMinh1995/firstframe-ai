import json
from concurrent.futures import ThreadPoolExecutor
from dataclasses import replace
from threading import Event
from uuid import uuid4

import pytest
from pydantic import create_model

from app.api.schemas.screenplays import BlockRevisionResult, SceneWritingResult, ScriptScene
from app.application import ai_provider as ai
from app.application.screenplay_composition import SceneComposition
from app.application.stream_blocks import BLOCK, ENVELOPE, BlockReader, request_blocks

A = {"kind": "action", "text": 'Huy mở [túi] {"vải"}.\nĐường \\ phố 🌿', "speaker": ""}
D = {"kind": "dialogue", "speaker": "MẸ", "text": "Ngồi xuống ăn với mẹ đi."}
SCENE = {"scene": {"heading": "NỘI. BẾP – NGÀY", "blocks": [A, D]}}
ID = str(uuid4())
SOURCE = ScriptScene(id=str(uuid4()), source_scene_id=str(uuid4()), heading="Bếp",
                     blocks=[dict(D, id=ID)])
QUERY = ai.StructuredRequest("reply", "input", SceneWritingResult, "screenplay_generation")
FINAL = ai.StructuredResult(SceneWritingResult.model_validate(SCENE), "fake")


class Writer:
    metadata = ai.ProviderMetadata("fake", "fixture", {})

    def __init__(self):
        self.started, self.release = Event(), Event()
        self.calls = []

    def supports_stream(self, request):
        return True

    def request_structured(self, request):
        self.calls.append("sync")
        self.started.set()
        assert self.release.wait(5)
        return FINAL

    def stream_structured(self, request):
        self.calls.append("stream")
        data = json.dumps(SCENE, ensure_ascii=False)
        for char in data[:-3]:
            yield ai.ContentDelta(char)
        self.started.set()
        assert self.release.wait(5)
        yield ai.ContentDelta(data[-3:])
        return FINAL


@pytest.fixture(autouse=True)
def enable(monkeypatch):
    monkeypatch.setenv("FIRSTFRAME_STRUCTURED_STREAM", "true")
    monkeypatch.setenv("FIRSTFRAME_STREAM_BLOCKS", "true")


def test_two_blocks_before_outer_close():
    fake, events = Writer(), []
    with ThreadPoolExecutor(1) as pool:
        pending = pool.submit(request_blocks, fake, QUERY, SOURCE, [], events.append)
        try:
            assert fake.started.wait(3)
            assert not pending.done()
            assert [e["block"] for e in events] == [A, D]
        finally:
            fake.release.set()
        assert pending.result() is FINAL
    assert [e["index"] for e in events] == [0, 1]
    assert fake.calls == ["stream"]


CHANGE = {"block_id": ID, "expected": D, "replacement": dict(D, text="Mẹ chờ con.")}
PATCH = {"replacements": [CHANGE]}
REVISED = BlockRevisionResult.model_validate(PATCH)


@pytest.mark.parametrize("ascii_only", [True, False])
@pytest.mark.parametrize(("value", "ids", "output"), [
    (SCENE, [], FINAL.output), (PATCH, [ID], REVISED),
    ({"scene": dict(reversed(SCENE["scene"].items()))}, [], FINAL.output),
])
def test_every_byte_boundary(value, ids, output, ascii_only):
    wire = json.dumps(value, ensure_ascii=ascii_only).encode()
    for pos in range(len(wire) + 1):
        events = []
        reader = BlockReader(SOURCE, ids, events.append)
        reader.feed(wire[:pos])
        reader.feed(wire[pos:])
        assert reader.finish(output)
        assert events == ([{"index": 0, "block_id": ID, "block": CHANGE["replacement"]}] if ids else
                          [{"index": 0, "block": A}, {"index": 1, "block": D}])


def test_single_bytes_do_not_publish_unfinished_elements():
    events = []
    reader = BlockReader(SOURCE, [], events.append)
    payload = json.dumps(SCENE, ensure_ascii=False).encode()
    first = payload.index(b"},") + 1
    for i, byte in enumerate(payload[:-4]):
        reader.feed(bytes([byte]))
        assert len(events) == int(i >= first - 1)
    assert not reader.finish(FINAL.output)
    assert events == [{"index": 0, "block": A}, None]


@pytest.mark.parametrize("item", [
    {"kind": "dialogue", "text": "Con"}, dict(D, speaker="  "),
    dict(A, speaker="MẸ"), dict(A, text=" \n"), dict(A, text="x" * 10001),
    dict(D, speaker="x" * 201), dict(A, reasoning="private"),
    dict(A, blocks=[D]), dict(A, text="\ud800"),
])
def test_bad_block_never_reaches_consumer(item):
    events = []
    reader = BlockReader(SOURCE, [], events.append)
    reader.feed(json.dumps({"scene": {"heading": "Bếp", "blocks": [item]}}))
    assert not reader.finish(FINAL.output)
    assert events == []


@pytest.mark.parametrize("raw", [
    b'{"extra":{"blocks":[', b'{"scene":{"other":[', b'{"scene":{"heading":" ","blocks":[',
    b'{"scene":{"blocks":1,"blocks":[', b'{"scene":{"blocks":[,',
    b'{"scene":{"blocks":[{"kind":"action","text":"X","te\\u0078t":"Y"},',
    b'{"scene":{"blocks":[{"kind":"action","text":"\xf0\x9f"},',
])
def test_wrong_path_duplicate_keys_and_invalid_utf8(raw):
    events = []
    reader = BlockReader(SOURCE, [], events.append)
    reader.feed(raw + json.dumps(A).encode() + b'],"heading":"B"} }')
    assert not reader.finish(FINAL.output)
    assert events == []


@pytest.mark.parametrize("end", [b"", b"]}", b",]}}", b"]}}{}", b'],"heading":"B"}}', b",null]}}"])
def test_retract_exactly_once_on_bad_tail(end):
    events = []
    reader = BlockReader(SOURCE, [], events.append)
    reader.feed(json.dumps(SCENE).encode()[:-3] + end)
    assert not reader.finish(FINAL.output)
    reader.feed(json.dumps(SCENE))
    reader.invalidate()
    assert [e and e["index"] for e in events] == [0, 1, None]


@pytest.mark.parametrize("change", [
    dict(CHANGE, block_id=str(uuid4())), dict(CHANGE, expected=dict(D, text="Khác")),
    dict(CHANGE, replacement=dict(A, speaker="MẸ")), dict(CHANGE, replacement=dict(D, speaker="")),
    dict(CHANGE, replacement=dict(D, speaker="HUY")), dict(CHANGE, replacement=A),
])
def test_replacement_fences(change):
    for rules in ({"dialogue_only": True}, {"speakers": {ID: D["speaker"]}}):
        events = []
        reader = BlockReader(SOURCE, [ID], events.append, **rules)
        reader.feed(json.dumps({"replacements": [change]}))
        assert not reader.finish(REVISED)
        assert events == []


def test_repeated_id_or_incomplete_selection():
    more = SOURCE.model_copy(update={"blocks": [*SOURCE.blocks, SOURCE.blocks[0].model_copy(
        update={"id": str(uuid4())})]})
    for ids, values in (([ID], [CHANGE, CHANGE]), ([b.id for b in more.blocks], [CHANGE])):
        events = []
        reader = BlockReader(more, ids, events.append)
        reader.feed(json.dumps({"replacements": values}))
        assert not reader.finish(REVISED)
        assert [e and e["block_id"] for e in events] == [ID, None]


def test_maximum_scene_and_buffer_limits():
    events = []
    blocks = [dict(A, text="🌿" * 1000) for _ in range(200)]
    blocks[-1]["text"] = "🌿" * 999
    scene = {"scene": {"heading": "A", "blocks": blocks}}
    reader = BlockReader(SOURCE, [], events.append)
    for part in json.JSONEncoder().iterencode(scene):
        reader.feed(part)
        assert len(reader.buf) <= BLOCK
    assert len(events) == 200 and reader.finish(SceneWritingResult.model_validate(scene))
    for items in (blocks[:-1] + [blocks[0]], [A] * 201):
        events.clear()
        reader = BlockReader(SOURCE, [], events.append)
        reader.feed(json.dumps({"scene": {"heading": "A", "blocks": items}}, ensure_ascii=False))
        assert not reader.active and not reader.buf and events[-1] is None
    for data in (b" " * (ENVELOPE + 1), b'{"scene":{"blocks":[{"text":"' + b"x" * BLOCK):
        reader = BlockReader(SOURCE, [], events.append)
        reader.feed(data)
        assert not reader.active and not reader.buf


@pytest.mark.parametrize("mode", ["off", "unsupported", "paced", "composed"])
def test_one_sync_call_without_preview(mode, monkeypatch):
    fake, events, query = Writer(), [], QUERY
    fake.release.set()
    if mode == "off":
        monkeypatch.delenv("FIRSTFRAME_STREAM_BLOCKS")
    elif mode == "unsupported":
        fake.supports_stream = lambda _: False
    else:
        model = SceneComposition if mode == "composed" else create_model("ShortFilmSceneDetails")
        query = replace(QUERY, response_model=model)
    assert request_blocks(fake, query, SOURCE, [], events.append) is FINAL
    assert fake.calls == ["sync"] and events == []


@pytest.mark.parametrize("mode", ["wire", "different", "consumer", "retraction"])
def test_late_failure_or_different_final(mode):
    fake, events = Writer(), []

    def stream(request):
        yield ai.ContentDelta(json.dumps(SCENE).replace("Huy", "Mai"))
        if mode == "wire":
            raise ai.ProviderRequestError("private")
        return FINAL

    def accept(event):
        events.append(event)
        if mode == "consumer" or (mode == "retraction" and event is None):
            raise TypeError("private")

    fake.stream_structured = stream
    if mode == "different":
        assert request_blocks(fake, QUERY, SOURCE, [], accept) is FINAL
    else:
        with pytest.raises(ai.ProviderRequestError) as error:
            request_blocks(fake, QUERY, SOURCE, [], accept)
        assert "private" not in str(error.value)
    assert [e and e["index"] for e in events] == ([0, None] if mode == "consumer" else [0, 1, None])
    assert fake.calls == []


def test_twenty_selected_blocks_at_size_limit():
    ids = [str(uuid4()) for _ in range(20)]
    old = dict(A, text="🌿" * 10000)
    new = dict(D, text="🌿" * (10000 - len(D["speaker"])))
    source = ScriptScene(id=SOURCE.id, source_scene_id=SOURCE.source_scene_id,
                         blocks=[dict(old, id=key) for key in ids])
    rows = [{"block_id": key, "expected": old, "replacement": new} for key in reversed(ids)]
    events = []
    reader = BlockReader(source, ids, events.append)
    for part in json.JSONEncoder().iterencode({"replacements": rows}):
        reader.feed(part)
        assert len(reader.buf) <= 2 * BLOCK
    assert reader.finish(BlockRevisionResult.model_validate({"replacements": rows}))
    assert [e["block_id"] for e in events] == ids[::-1]
    assert all(e["block"] == new and "expected" not in e for e in events)

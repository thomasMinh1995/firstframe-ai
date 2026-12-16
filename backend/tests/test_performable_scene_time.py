"""Timed generation must spend the scene budget before the cut, on playable material."""
import json

import pytest
from pydantic import ValidationError

from app.application.ai_provider import ProviderMetadata, StructuredResult, response_schema
from app.application.scene_development import performance_details, timed_beats
from app.application.screenplay_writing import write_scene
from test_gemini_provider import configured  # noqa: F401
from test_scene_development import END, OPEN, basket
from test_scene_dialogue_timing import ANSWER, ASK, scene, spoken


class ScenePerformance:
    metadata = ProviderMetadata("gemini", "flash-lite")

    def __init__(self, lines=None, dialogue=()):
        self.calls, self.lines, self.dialogue = [], lines or {}, dialogue

    def request_structured(self, request):
        self.calls.append(request)
        self.data = json.loads(request.input_text)
        self.model = request.response_model
        beats = self.data["approved_beats"]
        self.slots = {f"before_{i}": self.lines.get(i, "")
                      for i, beat in enumerate(beats, 1) if beat["reaction_slots"]}
        assert self.slots
        assert [b.get("lead_in") for b in beats] == [
            f"before_{i}" if beat["reaction_slots"] else None for i, beat in enumerate(beats, 1)]
        self.args = {"lead_ins": dict(reversed(self.slots.items()))}
        if "dialogue" in self.model.model_fields:
            self.args["dialogue"] = [dict(after_action=n, speaker=s, text=t) for n, s, t in self.dialogue]
        result = self.model.model_validate(self.args)
        return StructuredResult(output=result, model="flash-lite")


@pytest.mark.parametrize("index", [0, 1])
def test_wire_schema_names_each_playable_slot_and_leaves_the_cut_intact(index):
    provider = ScenePerformance({1: "Lan cúi nhìn nan tre.", 2: "Lan nhíu mày."})
    result = write_scene(basket(index), provider)
    request, = provider.calls
    schema = response_schema(request, "gemini")
    rules = schema["properties"]["lead_ins"]
    shape = schema["$defs"][rules["$ref"].split("/")[-1]]
    assert shape["additionalProperties"] is False
    assert set(shape["required"]) == set(shape["properties"]) == provider.slots.keys()
    assert "details" not in schema["properties"] and "performance_cues" not in provider.data
    assert result.parameters["request_bytes"] <= 12000
    assert "dialogue" not in schema["properties"]
    assert result.scene.blocks[0].text.startswith("Lan cúi nhìn nan tre.")
    assert result.scene.blocks[1].text.startswith("Lan nhíu mày.")
    actions = OPEN if index == 0 else END
    assert all(b.text.endswith(action) for b, action in zip(result.scene.blocks, actions, strict=True))
    assert result.scene.blocks[-1].text == actions[-1]


@pytest.mark.parametrize("bad", ["missing", "unknown", "list", "not_text", "unexpected_dialogue"])
def test_invalid_slot_identity_does_not_shift_onto_another_beat(bad):
    provider = ScenePerformance()
    write_scene(basket(), provider)
    args = provider.slots.copy()
    if bad == "missing":
        args.pop(next(iter(args)))
    if bad == "unknown":
        args["before_90"] = "Lan nhíu mày."
    if bad == "not_text":
        args[next(iter(args))] = 7
    with pytest.raises(ValidationError):
        payload = {"lead_ins": list(args.values()) if bad == "list" else args}
        if bad == "unexpected_dialogue":
            payload["dialogue"] = [{"speaker": "Lan", "text": "Ôi!"}]
        provider.model.model_validate(payload)


def test_no_named_lead_before_entrance_or_between_attempt_and_outcome():
    p = basket(0)
    actions = ["Lan bước vào hiên.", "Lan luồn nan tre.", "Nan tre bị kẹt.", "Lan dừng tay."]
    p.source_screenplay.source_outline.scenes[0].action = " ".join(actions)
    provider = ScenePerformance({2: "Lan nghiêng đầu."})
    result = write_scene(p, provider)
    assert "before_1" not in provider.slots and "before_3" not in provider.slots
    assert result.scene.blocks[0].text == actions[0]
    assert result.scene.blocks[2].text == actions[2]
    # Four movements plus one immediate outcome. Never count that result as a full response beat.
    assert result.parameters["performance"] == {"retained": 1, "estimated_seconds": 18}


def test_dialogue_response_with_action_before_the_closing_gesture():
    provider = ScenePerformance(
        {2: "Bà Tâm nhìn bàn tay Lan.", 3: "Lan buông tay. Lan xoay nhẹ cổ tay."},
        [(1, *ASK), (2, *ANSWER)])
    result = write_scene(scene(), provider)
    blocks = result.scene.blocks
    assert spoken(blocks) == [ASK, ANSWER]
    assert blocks[2].text == "Bà Tâm nhìn bàn tay Lan. " + END[1]
    assert blocks[4].text == "Lan xoay nhẹ cổ tay. " + END[2]
    assert blocks[-1].text == END[-1]
    assert len(provider.calls) == 1


def test_rehearsal_count_uses_only_surviving_material_and_adds_no_filler():
    empty = write_scene(basket(), ScenePerformance())
    unsafe = write_scene(basket(), ScenePerformance({1: "Bà Tâm buông tay. Lan nói: Chờ con."}))
    richer = write_scene(basket(), ScenePerformance({
        1: "Lan xoay nhẹ cổ tay. Lan nhíu mày.",
        2: "Lan nhíu mày. Lan ngước lên nhìn Bà Tâm.",
        3: "Lan đổi trọng tâm sang chân trái. Bà Tâm mím môi.",
    }))
    a, b, c = [s.parameters["performance"] for s in (empty, unsafe, richer)]
    assert a == b
    assert a["retained"] == 0 and c["retained"] == 5
    assert c["estimated_seconds"] > a["estimated_seconds"] > 0
    assert a["estimated_seconds"] < empty.parameters["target_scene_seconds"]
    for q in (empty, unsafe):
        assert [b.text for b in q.scene.blocks] == END


def gesture(phrase):
    cast = ["Bà Loan", "Lan"]
    entry = "Lan ngồi cạnh Bà Loan."
    beats = timed_beats(["Bà Loan giữ nan tre.", "Lan gật đầu."], cast, 60, False, True, entry)
    return performance_details(dict(approved_beats=beats, allowed_cast=cast, entry_state=entry),
                               ["Lan " + phrase + ".", ""], [])[0]


@pytest.mark.parametrize("detail", [
    "xoay cổ tay", "xoay nhẹ cổ tay", "đổi trọng tâm sang chân trái", "hạ thấp vai",
    "đưa tay lên xoa gáy", "lật ngửa bàn tay", "khép các ngón tay", "nhổm người về phía trước",
])
def test_allow_small_changes_in_the_performers_own_posture(detail):
    assert gesture(detail) == "Lan " + detail + ". "


@pytest.mark.parametrize("detail", [
    "xoay cổ tay Bà Loan", "hạ thấp vai rồi lấy nan tre", "đưa tay lên xoa gáy cho mẹ",
    "đổi trọng tâm sang chân trái và bước đi", "lật ngửa chiếc rổ", "khép các ngón tay giữ kim",
    "nhổm người về phía trước để bỏ đi", "xoay cổ tay thật đau", "co ngón tay rồi thả tay",
])
def test_a_change_of_posture_must_not_perform_future_actions_or_touch_someone_else(detail):
    assert gesture(detail) == ""


def test_dense_scene_with_a_long_lock_keeps_every_action_with_one_request():
    from test_scene_development import Writer
    p = basket(0, "4 phút")
    body = [f"Lan ghì đầu nan thứ {i}." for i in range(1, 11)]
    actions = [OPEN[0], *body, OPEN[-1]]
    p.source_screenplay.source_outline.scenes[0].action = " ".join(actions)
    before = write_scene(p, ScenePerformance())
    p.instructions += "a" * (12200 - before.parameters["request_bytes"])
    provider = Writer([""] * len(actions))
    after = write_scene(p, provider)
    request, = provider.calls
    assert after.parameters["request_bytes"] <= 12000 < after.parameters["original_request_bytes"]
    assert after.parameters["context_compacted"]
    assert json.loads(request.input_text)["author_request"] == p.instructions
    assert [b.text for b in after.scene.blocks] == actions


def test_ollama_still_uses_positional_reactions():
    from test_scene_development import Writer
    provider = Writer(["Lan nhìn nan tre.", "", ""])
    provider.metadata = ProviderMetadata("ollama", "local")
    result = write_scene(basket(0), provider)
    request, = provider.calls
    assert "details" in request.response_model.model_fields
    assert result.scene.blocks[0].text == "Lan nhìn nan tre. " + OPEN[0]
    assert result.scene.blocks[-1].text == OPEN[-1]


@pytest.mark.parametrize("invalid", [True, False])
def test_wire_rejects_positional_output_and_uses_only_named_slots(configured, monkeypatch, invalid):
    from app.application.ai_provider import MalformedProviderResponseError
    from app.infrastructure.provider_factory import create_provider
    import httpx
    from test_gemini_provider import answer

    def post(url, **kwargs):
        configured.append(kwargs["json"])
        body = configured[-1]
        schema = body["generationConfig"]["responseJsonSchema"]
        assert set(schema["properties"]) == {"lead_ins"}
        beats = json.loads(body["contents"][0]["parts"][0]["text"])["approved_beats"]
        values = {b["lead_in"]: "" for b in beats if "lead_in" in b}
        values["before_2"] = "Lan hạ vai."
        payload = (dict(lead_ins=list(values.values()), details=["look"] * len(beats))
                   if invalid else dict(lead_ins=values))
        return httpx.Response(200, json=answer(json.dumps(payload)))

    monkeypatch.setattr(httpx, "post", post)
    if invalid:
        with pytest.raises(MalformedProviderResponseError):
            write_scene(basket(0), create_provider())
    else:
        result = write_scene(basket(0), create_provider())
        assert result.scene.blocks[1].text == "Lan hạ vai. " + OPEN[1]
        assert result.scene.blocks[-1].text == OPEN[-1]
    assert len(configured) == 1

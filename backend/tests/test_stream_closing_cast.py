"""Compare the final cast at the outline boundary, before any Writer request."""
import json
import unicodedata

import pytest
from test_scene_review_anchors import project_client, proposal  # noqa: F401
from test_stream_story_transition import CHOICE, CUE, ENTRY, IDEA, RULE, START, TURN

from app.application.ai_provider import ProviderMetadata, StructuredResult
from app.application.scene_count import SceneCountConflict
from app.application.scene_suggestions import suggest_scenes


class ReviewReached(Exception):
    pass


class Outline:
    metadata = ProviderMetadata("fake", "scene")

    def __init__(self, cast, speaker):
        self.cast = cast
        self.speaker = speaker
        self.calls = []

    def request_structured(self, request):
        self.calls.append(request.stage)
        if request.stage == "outline_cut_review":
            raise ReviewReached(json.loads(request.input_text))
        assert request.stage == "scene_generation"
        return StructuredResult(request.response_model(closing_speaker=self.speaker, scenes=[
            dict(title="Trên đường", characters="Huy", action=" ".join([START.split(". ", 1)[1], CHOICE, TURN])),
            dict(title="Trong bếp", characters=self.cast, action=ENTRY + " " + CUE.split(" “")[0]),
        ]), "draft")


def run(proposal, engine, rules):
    context = proposal.source_outline.source.context
    context.idea = IDEA
    context.constraints = rules
    before = context.model_dump()
    try:
        suggest_scenes(proposal, engine, draft_config={}, review_uncertain=True)
    finally:
        assert context.model_dump() == before


@pytest.mark.parametrize("cast", ["Huy, Mẹ", "Huy và Mẹ", "Mẹ và Huy", "Huy & Mẹ", "Huy and Mẹ",
                                  unicodedata.normalize("NFD", "Huy và Mẹ")])
def test_author_confirmed_cast_reaches_review_once(proposal, cast):
    engine = Outline(cast, "Mẹ")
    with pytest.raises(ReviewReached) as review:
        run(proposal, engine, [RULE])
    assert engine.calls == ["scene_generation", "outline_cut_review"]
    first, last = review.value.args[0]["scenes"]
    assert first["characters"] == "Huy" and first["action"].endswith(TURN)
    assert last["characters"] == ("Mẹ, Huy" if cast.startswith("Mẹ") else "Huy, Mẹ")
    assert last["action"] == ENTRY + " " + CUE.replace("nói “", "nói: “") + "."


@pytest.mark.parametrize("cast,speaker,rule,code", [
    ("Huy", "Mẹ", RULE, "speaker_cast"),
    ("Huy và Mẹ", "Lan", RULE, "speaker_cast"),
    ("Huy và Mẹ", "Huy", RULE, "speaker_cue"),
    ("Huy và Mẹ", "Mẹ", RULE.replace("chỉ có Huy và mẹ", "không thêm nhân vật"), "speaker_cast"),
    ("Huy và Mẹ", "Mẹ", RULE.replace("Huy và mẹ", "Huy và mẹ kế"), "speaker_cast"),
    ("Huy và Mẹ", "Mẹ", RULE.replace("chỉ có Huy và mẹ", "“chỉ có Huy và mẹ”"), "speaker_cast"),
    ("Huy và Mẹ", "Mẹ", RULE + " Chỉ có Huy và Lan.", "speaker_cast"),
    ("Huy và Mẹ", "Mẹ", RULE.replace("chỉ có", "không chỉ có"), "speaker_cast"),
    ("Huy và Mẹ", "Mẹ", RULE.replace("Huy và mẹ", "Huy và mẹ và Lan"), "speaker_cast"),
    ("Huy và Mẹ và Lan", "Mẹ", RULE, "speaker_cast"),
    ("Mẹ và Mẹ", "Mẹ", RULE, "speaker_cast"),
    ("Lan và Mẹ", "Mẹ", RULE, "speaker_cast"),
    ("Huy và Mẹ (V.O.)", "Mẹ", RULE, "speaker_cast"),
])
def test_uncertain_or_conflicting_cast_stays_blocked(proposal, cast, speaker, rule, code):
    engine = Outline(cast, speaker)
    with pytest.raises(SceneCountConflict) as error:
        run(proposal, engine, [rule])
    assert code in error.value.outline_hints["2"]
    assert set(engine.calls) == {"scene_generation"}

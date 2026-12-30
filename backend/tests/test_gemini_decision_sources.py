"""Gemini supplies each anchor once. Old contradictory receipts remain invalid."""
from copy import deepcopy

import pytest
from test_critic_card_alignment import ADDRESS, request_for
from test_critic_source_cards import checked_output_for_visible_card

from app.application.revision_review import resolve_secondary_quotes


def sample():
    req, data, _ = request_for(ADDRESS)
    raw = checked_output_for_visible_card(data)
    raw["reviews"][0].pop("card_id")
    for row in raw["decision_checks"]:
        row.pop("card_ids")
        row["supporting_card_ids"] = []
    return req, data, raw


def test_one_selection_binds_the_review_and_its_citation():
    req, data, raw = sample()
    defs = req.response_model.model_json_schema()["$defs"]
    assert "card_id" not in defs["FocusedCardReview"]["properties"]
    assert "card_ids" not in defs["ScopedDecisionCheck"]["properties"]
    assert "supporting_card_ids" in defs["ScopedDecisionCheck"]["properties"]
    first, second = data["cards"][:2]
    raw["decision_checks"][0]["supporting_card_ids"] = [first["id"]]
    raw["decision_checks"][1]["draft_quote"]["card_id"] = first["id"]
    snapshot = deepcopy(raw)
    parsed = req.response_model.model_validate(raw)
    result = resolve_secondary_quotes(parsed, data)
    assert raw == snapshot
    assert result.reviews[0].card_id == second["id"]
    assert result.decision_checks[0].card_ids == [second["id"], first["id"]]
    assert result.decision_checks[0].draft_quote == second["text"]
    assert result.decision_checks[1].draft_quote == first["text"]
    assert req.response_model.model_validate(parsed.model_dump()) == parsed


@pytest.mark.parametrize("damage", ["missing", "duplicate", "outside", "mixed", "text", "hidden"])
def test_cannot_fabricate_an_anchor_or_mix_formats(damage):
    req, data, raw = sample()
    first = raw["decision_checks"][0]
    if damage == "missing":
        first["draft_quote"] = None
    elif damage == "duplicate":
        raw["decision_checks"][1]["decision_id"] = first["decision_id"]
    elif damage == "outside":
        first["supporting_card_ids"] = ["idea"]
    elif damage == "mixed":
        raw["reviews"][0]["card_id"] = data["cards"][0]["id"]
    elif damage == "text":
        first["draft_quote"] = "Other text"
    else:
        first["draft_quote"] = {"card_id": "section-55"}
    with pytest.raises(ValueError):
        req.response_model.model_validate(raw)


def test_address_evidence_excludes_narration_and_hidden_cards():
    req, data, _ = request_for(ADDRESS, previous="Bình nhìn cha. Bức tranh nghiêng. Bình cúi xuống. Cha đỡ khung.")
    assert data["address_evidence_card_ids"] == []
    assert "address_evidence_card_ids" in req.instructions


def test_speech_or_reported_address_can_supply_the_citation():
    from app.application.revision_review import address_evidence_card_ids

    cards = [{"id": str(i), "text": s} for i, s in enumerate([
        "Bình nhìn cha.", "Bình hỏi: “Ba đi à?”", "Bình gọi cha là ba.", "Bình định nói: “Ba đi à?”"])]
    assert address_evidence_card_ids(cards) == ["1", "2"]

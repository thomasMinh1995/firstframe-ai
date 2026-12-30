"""Gemini selects a visible source. Published quotes come from the frozen draft."""

import json
from copy import deepcopy

import httpx
import pytest
import test_plan_review_constraints as manual
import test_recover_plan_review as recovery
from test_critic_card_alignment import ADDRESS, request_for
from test_critic_optional_advice import LINE, NOTE, critic
from test_decision_checks import checked_output
from test_draft_runs import drafting, project_client  # noqa: F401
from test_plan_review_constraints import answer as text_answer
from test_revision_review import context_fixture

from app.application.dataset_corrections import validate_corrections
from app.application.review_failure import ReviewEvidenceError
from app.application.revision_review import review_context
from app.application.workflow import _card_review_schema


def select_cards(review, checks):
    for row in checks:
        row["draft_quote"] = {"card_id": row["card_ids"][0]}


@pytest.mark.parametrize("language", ["vi", "en"])
def test_wire_only_offers_visible_ids(language):
    previous = "Bình nhìn cha. Bức tranh nghiêng. Bình cúi xuống. Cha đỡ khung."
    req, data, _ = request_for(ADDRESS, previous=previous, language=language)
    schema = req.response_model.model_json_schema()
    quote = schema["$defs"]["ScopedDecisionCheck"]["properties"]["draft_quote"]
    (ref,) = [t["$ref"] for t in quote["anyOf"] if "$ref" in t]
    source = schema["$defs"][ref.split("/")[-1]]
    assert set(source["properties"]["card_id"]["enum"]) == {c["id"] for c in data["cards"]}
    assert not source["additionalProperties"]
    assert "section-0-part-3" not in json.dumps(schema)
    assert all(c["text"] not in json.dumps(schema, ensure_ascii=False) for c in data["cards"])
    assert "draft_quote.card_id" in req.instructions
    assert "chép một đoạn ngắn" not in req.instructions and "copy a short continuous" not in req.instructions


def test_identical_text_never_transfers_the_main_anchor():
    def wrong_id(review, checks):
        select_cards(review, checks)
        checks[1].update(card_ids=["section-0", "section-1"], draft_quote={"card_id": "section-0"})

    with pytest.raises(ReviewEvidenceError) as err:
        critic(setup=LINE, edit=wrong_id)
    assert err.value.code == "invalid_quote"


@pytest.mark.parametrize("damage", ["outside", "missing", "wrong_word", "redacted", "observation", "advice"])
def test_do_not_publish_a_fabrication_or_silently_repair_a_legacy_quote(damage):
    def change(review, checks):
        if damage == "outside":
            select_cards(review, checks)
            checks[0]["draft_quote"] = {"card_id": "section-1"}
        elif damage == "missing":
            select_cards(review, checks)
            checks[0]["draft_quote"] = None
        elif damage == "observation":
            review["observation"] = "Lời của nhân vật là ‐‐‐ trong đoạn kết."
        elif damage != "advice":
            checks[1]["draft_quote"] = (
                LINE.replace("giờ", "giơ") if damage == "wrong_word" else "Ông hỏi: ‐‐‐"
            )

    calls = []
    suggestion = "Có giữ lời --- không?" if damage == "advice" else "Có giữ câu hỏi không?"
    with pytest.raises(ReviewEvidenceError) as err:
        critic(edit=change, calls=calls, suggestion=suggestion)
    assert err.value.code == "invalid_quote" and calls == ["evaluation"]


def test_uncertainty_is_not_an_approval_and_raw_response_is_intact():
    artifact = critic(edit=select_cards)
    (note,) = artifact.revision_notes
    assert artifact.passed is None and note.suggestion == "" and note.observation == NOTE
    assert note.targets[0].quote == LINE


def test_absent_basis_is_only_valid_for_an_open_or_unrelated_choice():
    def change(review, checks):
        select_cards(review, checks)
        checks[0].update(draft_comparison="not_applicable", draft_quote=None, card_ids=[])

    assert critic(edit=change).passed is None


def by_reference(body, case, english=False):
    data = text_answer(body, case, english).json()
    part = data["candidates"][0]["content"]["parts"][0]
    value = json.loads(part["text"])
    select_cards(value["reviews"][0], value["decision_checks"])
    part["text"] = json.dumps(value)
    return httpx.Response(200, json=data)


def by_anchor(body, case, english=False):
    data = by_reference(body, case, english).json()
    part = data["candidates"][0]["content"]["parts"][0]
    value = json.loads(part["text"])
    value["reviews"][0].pop("card_id")
    for check in value["decision_checks"]:
        check["supporting_card_ids"] = check.pop("card_ids")[1:]
    part["text"] = json.dumps(value)
    return httpx.Response(200, json=data)


def by_role(body, case, english=False):
    data = by_anchor(body, case, english).json()
    part = data["candidates"][0]["content"]["parts"][0]
    value = json.loads(part["text"])
    review = value["reviews"][0]
    assert review.pop("related_card_id") is None
    review["related_source"] = "none"
    part["text"] = json.dumps(value)
    return httpx.Response(200, json=data)


@pytest.mark.parametrize("respond", [by_reference, by_anchor, by_role])
@pytest.mark.parametrize("backend", ["developer", "vertex"])
@pytest.mark.parametrize("stream", [False, True])
@pytest.mark.parametrize("english", [False, True])
def test_manual_and_stream_keep_the_author_draft(project_client, monkeypatch, backend, stream, english, respond):  # noqa: F811
    client, _ = project_client
    url = manual.saved_plan(english, "safe")
    before = client.get(url).json()
    monkeypatch.setattr(manual, "answer", respond)
    calls = manual.mock_gemini(monkeypatch, backend, "safe", english)
    response = client.post(
        url + ("/review/stream" if stream else "/review"), json={"revision": before["revision"]}
    )
    assert len(calls) == 1 and response.status_code == 200
    after = client.get(url).json()
    assert after["feedback_is_current"] and after["draft"] == before["draft"]
    assert after["revision"] > before["revision"]


@pytest.mark.parametrize("backend", ["developer", "vertex"])
@pytest.mark.parametrize("respond", [by_reference, by_anchor, by_role])
def test_restart_reuses_the_pointer_once_on_the_original_revision(drafting, monkeypatch, backend, respond):  # noqa: F811
    monkeypatch.setattr(recovery, "answer", respond)
    run = recovery.experiment(drafting, monkeypatch, backend=backend)
    result, saved = recovery.resume(run)
    assert not result["review_error"] and len(run.sends) == 1
    assert saved["plan_review"] and saved["project"]["draft"] == run.before["candidate"]["draft"]
    (call,) = [c for c in recovery.read(run)["calls"] if c["stage"] == "evaluation"]
    assert call == run.before["calls"][-1]
    assert isinstance(call["output"]["decision_checks"][0]["draft_quote"], dict)


@pytest.mark.parametrize("legacy", [False, True])
def test_recorded_review_uses_its_own_contract_and_visible_cards(legacy):
    ctx = review_context(*context_fixture(), True)
    raw = checked_output(ctx)
    select_cards(raw["reviews"][0], raw["decision_checks"])
    ctx["passages"] = [{k: v for k, v in p.items() if k != "text"} for p in ctx["passages"]]
    req = {
        "input_text": "Card review context (JSON data):\n" + json.dumps(ctx),
        "response_schema": _card_review_schema(ctx, card_source=True).model_json_schema(),
    }
    sample = {
        "status": "completed",
        "steps": [{"stage": "evaluation", "status": "completed", "output": {}, "request": req}],
    }
    defs = req["response_schema"]["$defs"]
    if legacy:
        review_fields = defs["FocusedCardReview"]["properties"]
        review_fields.pop("related_source", None)
        review_fields["related_card_id"] = defs["DraftSource"]["properties"]["card_id"]
        # Pre-migration datasets retain an explicit review anchor and full citation lists.
        defs["FocusedCardReview"]["properties"]["card_id"] = defs["DraftSource"]["properties"]["card_id"]
        properties = defs["ScopedDecisionCheck"]["properties"]
        properties["card_ids"] = properties.pop("supporting_card_ids")
    snapshot = deepcopy(raw)
    assert validate_corrections(sample, {"0": raw})["0"] == snapshot == raw
    single = deepcopy(raw)
    single["reviews"][0].pop("card_id")
    for check in single["decision_checks"]:
        check["supporting_card_ids"] = check.pop("card_ids")[1:]
    if legacy:
        with pytest.raises(ValueError):
            validate_corrections(sample, {"0": single})
    else:
        assert validate_corrections(sample, {"0": single})["0"] == snapshot
    linked = deepcopy(single)
    review = linked["reviews"][0]
    other = review.pop("related_card_id")
    review["related_source"] = "first_support"
    target = next(row for row in linked["decision_checks"] if row["decision_id"] == review["decision_id"])
    target["supporting_card_ids"] = [other]
    if legacy:
        with pytest.raises(ValueError):
            validate_corrections(sample, {"0": linked})
    else:
        receipt = validate_corrections(sample, {"0": linked})["0"]
        assert receipt["reviews"] == snapshot["reviews"]
        assert validate_corrections(sample, {"0": receipt})["0"] == receipt
        # The preceding single-anchor contract still required a separate related ID.
        fields = defs["FocusedCardReview"]["properties"]
        fields.pop("related_source")
        fields["related_card_id"] = defs["DraftSource"]["properties"]["card_id"]
        with pytest.raises(ValueError):
            validate_corrections(sample, {"0": linked})
        assert validate_corrections(sample, {"0": single})["0"] == snapshot
    for claim in ("Có lời “Ngoài nguồn”.", "Không còn lời ‐‐‐."):
        wrong = deepcopy(raw)
        wrong["reviews"][0]["observation"] = claim
        with pytest.raises(ValueError):
            validate_corrections(sample, {"0": wrong})
    req["response_schema"] = _card_review_schema(ctx).model_json_schema()
    with pytest.raises(ValueError):
        validate_corrections(sample, {"0": raw})


@pytest.mark.parametrize(
    "source",
    [{"card_id": "section-0-part-3"}, {"card_id": "idea"}, {"card_id": "section-0", "text": "Giả mạo."}],
)
def test_cannot_supply_hidden_text_or_use_an_author_choice_as_a_card(source):
    req, data, _ = request_for(
        ADDRESS, previous="Bình nhìn cha. Bức tranh nghiêng. Bình cúi xuống. Cha đỡ khung."
    )
    raw = checked_output_for_visible_card(data)
    req.response_model.model_validate(raw)
    raw["decision_checks"][0]["draft_quote"] = source
    with pytest.raises(ValueError):
        req.response_model.model_validate(raw)


def checked_output_for_visible_card(data):
    first, second = data["cards"][:2]
    return {
        "reviews": [
            {
                "card_id": second["id"],
                "related_card_id": first["id"],
                "decision_id": "idea",
                "observation": NOTE,
                "comparison": "uncertain",
                "suggestion": "",
            }
        ],
        "passed": False,
        "rubric_scores": None,
        "decision_checks": [
            {
                "decision_id": d["id"],
                "card_ids": [second["id"]],
                "draft_quote": {"card_id": second["id"]},
                "draft_comparison": "uncertain",
                "draft_reason": NOTE,
                "suggestion_comparison": "not_applicable",
                "suggestion_reason": "Không đề xuất.",
            }
            for d in data["decisions"]
        ],
    }

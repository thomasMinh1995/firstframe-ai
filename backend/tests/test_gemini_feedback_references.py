"""Gemini can name two sources consistently but omit the second link."""
import json
from copy import deepcopy
from types import SimpleNamespace

import httpx
import pytest
import test_recover_plan_review as recovery
from test_critic_source_cards import by_role, checked_output_for_visible_card
from test_draft_runs import drafting, project_client  # noqa: F401

from app.application.prompt_loader import PromptLoader
from app.application.review_failure import ReviewEvidenceError
from app.application.revision_review import review_context
from app.application.workflow import LLMEvaluationLayer


def evaluate(*, language="vi", mode="none", change=None, reverse=False, literal=False):
    english = language == "en"
    opening = "Mai opens the box." if english else "Mai mở hộp."
    repeat = "Mai opens the box again." if english else "Mai mở hộp lần nữa."
    if literal:
        repeat = "Mai đọc mã ở section-0."
    draft = dict(title="Chiếc hộp", logline="Mai mở hộp.", sections=[
        dict(title="Middle", content=f"{opening} Mai lấy chìa khóa. {repeat}")])
    author = dict(idea="Chìa khóa.", constraints=["Mai mở hộp một lần."], clarifications=[])
    ctx = review_context(draft, None, author, not english)
    first, middle, last = ctx["cards"][:3]
    main, other = (first, last) if reverse else (last, first)
    a, b = main["id"], other["id"]
    raw = checked_output_for_visible_card(ctx)
    observation = (f"The action in {a} repeats the gesture in {b}." if english else
                   f"Động tác ‘Mai mở hộp’ ở {a} lặp lại hành động trong {b}.")
    raw["reviews"] = [dict(decision_id="constraint-0", comparison="mismatch", related_source=mode,
                           observation=observation, suggestion="Remove the repeat." if english else "Bỏ lần lặp.")]
    idea, selected = raw["decision_checks"]
    for row in [idea, selected]:
        row.pop("card_ids")
        row.update(draft_quote={"card_id": first["id"]}, supporting_card_ids=[],
                   draft_comparison="aligned", suggestion_comparison="aligned")
    selected.update(draft_quote={"card_id": a}, supporting_card_ids=[b, a], draft_comparison="mismatch",
                    draft_reason=f"Repeated in {a} and {b}.")
    if change:
        change(raw["reviews"][0], selected, idea, a, b, middle["id"])
    saved = deepcopy((raw, ctx))
    calls, receipts = [], []

    def send(req):
        calls.append(req.stage)
        result = req.response_model.model_validate(raw)
        receipts.append((result, result.model_dump()))
        return SimpleNamespace(output=result)

    provider = SimpleNamespace(metadata=SimpleNamespace(provider="gemini", model="flash"), request_structured=send)
    layer = LLMEvaluationLayer(provider, PromptLoader(), SimpleNamespace(load_rubric=lambda *_: {}))
    plan = SimpleNamespace(target_response_language=language, review_context=ctx,
                           metadata=SimpleNamespace(domain_id="short-film", artifact_id="draft"))
    try:
        result = layer.evaluate(plan, SimpleNamespace(metadata=plan.metadata))
    finally:
        assert calls == ["evaluation"] and (raw, ctx) == saved
        for response, snapshot in receipts:
            assert response.model_dump() == snapshot
    assert result.passed is False
    note, = result.revision_notes
    assert note.comparison == "mismatch" and note.decision_id == "constraint-0"
    assert note.observation in str(result.findings) and note.suggestion in str(result.findings)
    return note, result.findings, main, other


@pytest.mark.parametrize("mode", ["none", "first_support"])
@pytest.mark.parametrize("language", ["vi", "en"])
@pytest.mark.parametrize("reverse", [False, True])
def test_two_locations_use_reading_order_without_changing_the_edit_target(mode, language, reverse):
    note, findings, main, other = evaluate(mode=mode, language=language, reverse=reverse)
    assert [(t.target_id, t.quote) for t in note.targets] == [(c["id"], c["text"]) for c in (main, other)]
    assert "section-" not in str(findings) and "section-" not in note.observation
    if language == "vi":
        assert "‘Mai mở hộp’" in note.observation
        assert ("đoạn sau" if reverse else "đoạn trước") in note.observation
    else:
        assert ("later passage" if reverse else "earlier passage") in note.observation


def test_advice_can_refer_to_the_confirmed_main_card_without_adding_another_link():
    def change(note, row, idea, a, b, middle):
        note.update(observation="Hành động bị lặp.", suggestion=f"Bỏ lần lặp ở {a}.")

    note, _, main, _ = evaluate(change=change)
    assert note.suggestion == "Bỏ lần lặp ở đoạn này."
    assert [t.target_id for t in note.targets] == [main["id"]]


@pytest.mark.parametrize("damage", [
    "absent", "wrong_row", "ambiguous", "different_reason", "unknown", "constraint",
    "quoted", "suffix", "unsupported_advice", "wrong_quote", "unsafe", "only_one", "wrong_pair",
    "quoted_reason", "partial_id", "unrelated_location",
])
def test_dont_guess_a_source_or_weaken_publication_checks(damage):
    def change(note, row, idea, a, b, middle):
        if damage in ("absent", "wrong_row"):
            row["supporting_card_ids"] = []
            if damage == "wrong_row":
                idea["supporting_card_ids"] = [b]
        elif damage == "ambiguous":
            row["supporting_card_ids"].append(middle)
        elif damage == "different_reason":
            row["draft_reason"] = f"Đối chiếu {a} và {middle}."
        elif damage == "quoted_reason":
            row["draft_reason"] = f"Nhân vật đọc ‘{a} và {b}’."
        elif damage == "partial_id":
            row["draft_reason"] = f"Ở {a} và {b}-extra."
        elif damage == "unrelated_location":
            note["observation"] = f"Động tác ở {a} khác ở {middle}."
        elif damage == "unknown":
            note["observation"] += " Xem ở section-88."
        elif damage == "constraint":
            note["observation"] += " Xem ở constraint-0."
        elif damage == "quoted":
            note["observation"] = f"‘Mai mở hộp ở {a}’ lặp ở {b}."
        elif damage == "suffix":
            note["observation"] += f" Ở {a}-extra."
        elif damage == "unsupported_advice":
            note["suggestion"] = f"Bỏ chi tiết trong {middle}."
        elif damage == "wrong_quote":
            note["observation"] += " “Mai giấu hộp.”"
        elif damage == "unsafe":
            row["suggestion_comparison"] = "mismatch"
        elif damage == "only_one":
            note["observation"] = f"Bị lặp trong {b}."
        else:
            note["related_source"] = "first_support"
            row["supporting_card_ids"] = [middle, b]

    with pytest.raises(ReviewEvidenceError):
        evaluate(change=change)


def test_quoted_author_text_is_preserved_even_when_it_contains_a_location():
    def change(note, row, idea, a, b, middle):
        note["observation"] = "Câu ‘Mai đọc mã ở section-0.’ không khớp."

    note, _, main, _ = evaluate(change=change, literal=True)
    assert note.observation == "Câu ‘Mai đọc mã ở section-0.’ không khớp."
    assert [t.target_id for t in note.targets] == [main["id"]]


@pytest.mark.parametrize("backend", ["developer", "vertex"])
@pytest.mark.parametrize("numbered", [False, True])
def test_resume_renders_two_targets_from_one_unchanged_gemini_receipt(
    drafting, monkeypatch, backend, numbered,  # noqa: F811
):
    def reply(body, case, english):
        data = by_role(body, case, english).json()
        part = data["candidates"][0]["content"]["parts"][0]
        raw = json.loads(part["text"])
        context = json.loads(body["contents"][0]["parts"][0]["text"].split("Card review context (JSON data):\n")[1])
        first, second = context["cards"][:2]
        a, b = first["id"], second["id"]
        row = raw["decision_checks"][1]
        row["supporting_card_ids"] = [b, a]
        if numbered:
            row["draft_reason"] = "Đối chiếu Card 1 và Card 2."
            raw["reviews"][0]["observation"] = (
                f'Card 1 có «{first["text"]}», Card 2 có «{second["text"]}». Cần làm rõ bối cảnh.'
            )
        else:
            row["draft_reason"] = f"Đối chiếu {a} với {b}."
            raw["reviews"][0]["observation"] = f"Bối cảnh ở {a} không khớp với địa điểm trong {b}."
        part["text"] = json.dumps(raw)
        return httpx.Response(200, json=data)

    monkeypatch.setattr(recovery, "answer", reply)
    run = recovery.experiment(drafting, monkeypatch, backend=backend)
    info, saved = recovery.resume(run)
    assert len(run.sends) == 1 and not info.get("review_error")
    assert saved["project"]["draft"] == run.before["candidate"]["draft"]
    call, = [row for row in recovery.read(run)["calls"] if row["stage"] == "evaluation"]
    assert call == run.before["calls"][-1]
    original, = call["output"]["reviews"]
    marker = "Card " if numbered else "section-"
    assert original["related_card_id"] is None and marker in original["observation"]
    note, = saved["plan_review"]["revision_notes"]
    assert marker not in note["observation"]
    assert [t["target_id"] for t in note["targets"]] == call["output"]["decision_checks"][1]["card_ids"]

"""Repetition without a supporting ID needs two independently verifiable locations."""
import json

import httpx
import pytest
import test_gemini_feedback_references as fixtures
import test_plan_review_constraints as manual
from test_critic_source_cards import by_role
from test_projects import project_client  # noqa: F401

from app.api.routes import projects
from app.api.schemas.projects import ProjectResponse, StoryDraft
from app.application.review_failure import ReviewEvidenceError


def repetition(note, row, idea, main, earlier, middle):
    note["observation"] = (
        f"Trong đoạn {main}, chi tiết mở hộp bị lặp lại thừa thãi sau khi đã thực hiện ở {earlier}."
    )
    row.update(supporting_card_ids=[main], draft_reason="Thao tác mở hộp bị lặp lại sai thứ tự.")


@pytest.mark.parametrize("support", [True, False])
def test_repeated_action_links_an_omitted_source_without_rewriting_the_receipt(support):
    def change(note, row, *args):
        repetition(note, row, *args)
        if not support:
            row["supporting_card_ids"] = []

    note, findings, main, earlier = fixtures.evaluate(change=change)
    assert note.observation == "Trong đoạn này, chi tiết mở hộp bị lặp lại thừa thãi sau khi đã thực hiện ở đoạn trước đó."
    assert note.suggestion == "Bỏ lần lặp."
    assert [(t.target_id, t.quote) for t in note.targets] == [(c["id"], c["text"]) for c in (main, earlier)]
    assert "section-" not in str(findings)
    assert all(t.quote in findings[0].message for t in note.targets)


def context_with(monkeypatch, edit):
    original = fixtures.review_context

    def context(*args):
        ctx = original(*args)
        edit(ctx)
        return ctx

    monkeypatch.setattr(fixtures, "review_context", context)


def test_english_action_is_checked_against_the_selected_constraint(monkeypatch):
    def edit(ctx):
        ctx["decisions"][1]["text"] = "Show opening the box once."
        ctx["cards"][0]["text"] = "Mai starts opening the box."
        ctx["cards"][2]["text"] = "Mai is opening the box again."

    def change(note, row, idea, main, earlier, middle):
        note["observation"] = f"In passage {main}, opening the box is repeated after it already occurred in {earlier}."
        row.update(supporting_card_ids=[], draft_reason="Opening the box is repeated unnecessarily.")

    context_with(monkeypatch, edit)
    note, _, main, earlier = fixtures.evaluate(change=change, language="en")
    assert note.observation == "In this passage, opening the box is repeated after it already occurred in the earlier passage."
    assert [t.target_id for t in note.targets] == [main["id"], earlier["id"]]


@pytest.mark.parametrize("damage", [
    "wrong_action", "wrong_main", "same", "missing", "absent", "partial", "third", "quoted",
    "reason", "negative_reason", "reason_id", "contradictory", "unsafe", "advice", "no_mismatch",
    "unchecked", "single_word", "label", "denial", "question", "future", "extra_claim",
])
def test_incomplete_evidence_does_not_grant_a_link(damage):
    def change(note, row, idea, main, earlier, middle):
        repetition(note, row, idea, main, earlier, middle)
        text = note["observation"]
        if damage == "wrong_action":
            note["observation"] = text.replace("mở hộp", "lấy chìa khóa")
        elif damage == "wrong_main":
            note["observation"] = text.replace(main, middle)
        elif damage in {"same", "missing", "absent", "partial"}:
            other = {"same": main, "missing": middle, "absent": "section-99", "partial": earlier + "-extra"}
            note["observation"] = text.removesuffix(earlier + ".") + other[damage] + "."
        elif damage == "third":
            note["observation"] += f" Xem thêm {middle}."
        elif damage == "quoted":
            note["observation"] = f"‘{text}’"
        elif damage == "reason":
            row["draft_reason"] = "Động tác lấy chìa khóa bị lặp lại."
        elif damage == "negative_reason":
            row["draft_reason"] = "Mở hộp không bị lặp lại."
        elif damage == "label":
            note["suggestion"] += " Xem Card 2."
        elif damage == "denial":
            row["draft_reason"] = "Không phải thao tác mở hộp bị lặp lại."
        elif damage == "question":
            row["draft_reason"] = "Có phải thao tác mở hộp bị lặp lại?"
        elif damage == "reason_id":
            row["draft_reason"] += f" Xem {middle}."
        elif damage == "contradictory":
            row["supporting_card_ids"] = [middle]
        elif damage == "unsafe":
            row["suggestion_comparison"] = "mismatch"
        elif damage == "advice":
            note["suggestion"] += f" Bỏ {earlier}."
        elif damage == "no_mismatch":
            note["comparison"] = "uncertain"
        elif damage == "unchecked":
            row["draft_comparison"] = "aligned"
        elif damage == "single_word":
            note["observation"] = text.replace("mở hộp", "hộp")
        elif damage == "extra_claim":
            note["observation"] += " Mỗi thẻ là một cảnh."

    with pytest.raises(ReviewEvidenceError):
        fixtures.evaluate(change=change, reverse=damage == "future")


@pytest.mark.parametrize("damage", [
    "scope", "split", "ambiguous", "wrong_choice", "quoted_action", "negated_action", "partial_action", "missing_main",
    "open_choice", "quoted_gap", "question_card",
])
def test_locations_alone_are_not_evidence(monkeypatch, damage):
    def edit(ctx):
        first, middle, main = ctx["cards"][:3]
        if damage == "scope":
            ctx["focus_card_ids"] = [first["id"], main["id"]]
        elif damage == "split":
            passage, = ctx["passages"]
            ctx["passages"] = [dict(passage, card_ids=[c["id"]]) for c in (first, middle, main)]
        elif damage == "ambiguous":
            middle["text"] = "Mai mở hộp khác."
        elif damage == "wrong_choice":
            ctx["decisions"][1]["text"] = "Chỉ lấy chìa khóa một lần."
        elif damage == "open_choice":
            ctx["decisions"][1]["text"] = "Mai mở hộp mấy lần?"
        elif damage == "quoted_gap":
            first["text"] = 'Mai mở “bí mật” hộp.'
        elif damage == "question_card":
            first["text"] = "Mai mở hộp?"
        elif damage == "quoted_action":
            first["text"] = "Mai nói “mở hộp”."
        elif damage == "negated_action":
            first["text"] = "Mai không mở hộp."
        elif damage == "partial_action":
            first["text"] = "Mai mở hộpabc."
        else:
            main["text"] = "Mai chờ đợi."

    context_with(monkeypatch, edit)
    with pytest.raises(ReviewEvidenceError):
        fixtures.evaluate(change=repetition)


def test_reopen_review_preserves_two_sources_on_the_original_revision(project_client, monkeypatch):  # noqa: F811
    client, _ = project_client
    lines = ["An gấp khăn.", "An kéo ghế.", "An gấp khăn lần nữa."]
    draft = StoryDraft(title="An", logline="An dọn bàn.", sections=[
        {"title": "Middle", "purpose": "Chuẩn bị", "content": " ".join(lines)},
    ])
    project = ProjectResponse(id="fold", updated_at="2026-12-31", title=draft.title, idea=draft.logline,
                              response_language="vi", constraints=["Gấp khăn một lần.", "Không thoại", "Một cảnh"],
                              draft=draft)
    projects.get_project_store().create(project.model_dump(mode="json", exclude_computed_fields=True))

    def reply(body, case, english):
        data = by_role(body, case, english).json()
        part = data["candidates"][0]["content"]["parts"][0]
        raw = json.loads(part["text"])
        raw["decision_checks"][1].update(draft_quote={"card_id": "section-0-part-2"},
                                         draft_reason="Hành động gấp khăn bị lặp lại.")
        raw["reviews"][0].update(observation=(
            "Ở đoạn section-0-part-2, thao tác gấp khăn lặp lại sau khi đã xuất hiện tại đoạn section-0."
        ), suggestion="Bỏ lần gấp khăn sau.")
        part["text"] = json.dumps(raw)
        return httpx.Response(200, json=data)

    monkeypatch.setattr(manual, "answer", reply)
    calls = manual.mock_gemini(monkeypatch, "developer", "safe")
    url = "/api/projects/fold"
    before = client.get(url).json()
    result = client.post(url + "/review", json={"revision": before["revision"]})
    assert result.status_code == 200 and len(calls) == 1
    after = client.get(url).json()
    assert after["feedback_is_current"] and after["feedback_source"]["revision"] == before["revision"]
    assert after["draft"] == before["draft"] == after["feedback_source"]["draft"]
    note, = after["feedback"]["revision_notes"]
    assert note["observation"] == "Ở đoạn này, thao tác gấp khăn lặp lại sau khi đã xuất hiện tại đoạn trước đó."
    assert [(t["target_id"], t["quote"]) for t in note["targets"]] == [
        ("section-0-part-2", lines[2]), ("section-0", lines[0]),
    ]

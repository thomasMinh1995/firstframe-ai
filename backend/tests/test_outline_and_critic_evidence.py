"""Synthetic action and reference counterexamples, independent of QA briefs."""

from copy import deepcopy

import pytest
from test_action_order_and_scene_dialogue import OPEN, SET
from test_critic_source_cards import checked_output_for_visible_card
from test_dialogue_before_action import MOVE, OFFER, ORDER, setup_scene
from test_staging_scene_evidence import ASK, END, RULE, scene, source

from app.application.outline_cuts import outline_cut_problem
from app.application.revision_review import (
    render_gemini_references,
    resolve_secondary_quotes,
    review_context,
    validate_feedback_for_publication,
)
from app.application.short_film_beats import direct_permission
from app.application.workflow import _card_review_schema, _observation_only, revision_evaluation

REPLY = "Bà Tâm nói với Lan rằng con cứ từ từ giữ cạnh bên này để mẹ nâng bên kia lên cùng lúc."


@pytest.mark.parametrize(
    "reply,ok",
    [
        (REPLY, True),
        (REPLY.replace("cứ từ từ ", ""), True),
        (REPLY.replace("với Lan", "với Mai"), False),
        (REPLY.replace("nâng", "định nâng"), False),
        (REPLY.replace("mẹ nâng", "con nâng"), False),
        (REPLY.replace("bên kia", "bên này"), False),
        (REPLY.replace("cùng lúc.", "cùng lúc?"), False),
        (REPLY.replace("nói", "chưa nói"), False),
    ],
)
def test_a_directed_division_of_work_is_speech_before_the_lift(reply, ok):
    _, outline = setup_scene(OFFER, reply, MOVE)
    assert (outline_cut_problem(outline.source.context, outline.scenes) is None) is ok
    _, early = setup_scene(OFFER, MOVE, reply)
    assert outline_cut_problem(early.source.context, early.scenes)


ASKED = "Lan nói xin bố cho con thu tiếng đàn."


def test_spoken_request_matches_the_performed_action():
    ctx = source(
        ASK + " Cô chuẩn bị máy, đợi bố đồng ý.", "Cảnh một kết khi " + SET, RULE + " " + END
    )

    def check(before):
        return outline_cut_problem(ctx, [scene(f"{before} {SET}"), scene(ORDER)], target=1)

    assert not check(ASKED + " " + OPEN)
    assert check(OPEN + " " + ASKED)
    for bad in ("định nói", "không nói", "nói sẽ", "nói chưa"):
        assert check(ASKED.replace("nói", bad) + " " + OPEN)
    for bad in ("mẹ", "ông khác"):
        assert check(ASKED.replace("bố", bad) + " " + OPEN)
    assert check(ASKED.replace("đàn", "sáo") + " " + OPEN)
    _, spoken = direct_permission(ASKED, ["Lan", "Ông Hải"])
    assert spoken.speaker == "Lan" and "thu tiếng đàn" in spoken.text


@pytest.mark.parametrize(
    "action,ok",
    [
        ("kéo chân ghế gỗ về phía vùng có sáng", True),
        ("kéo chân chiếc ghế sang chỗ có nắng", True),
        ("kéo chân ghế về phía tối", False),
        ("kéo chân ghế rời về phía sáng", False),
        ("nắm chân ghế về phía sáng", False),
        ("định kéo chân ghế về phía sáng", False),
        ("kéo chân ghế để dịch về phía sáng", False),
        ("kéo chân ghế", False),
    ],
)
def test_chair_motion_requires_the_actor_order_and_destination(action, ok):
    ctx = source("Lan dọn chỗ.", "Cảnh hai, Lan dời máy khỏi chỗ nắng rồi kéo ghế về phía sáng.")
    move = "Lan dời máy khỏi chỗ nắng."
    pull = f"Lan {action}."

    def check(text):
        return outline_cut_problem(ctx, [scene("Lan ngồi."), scene(text)], target=2)

    assert (check(move + " " + pull) is None) is ok
    assert check(pull + " " + move)
    assert check(move + " " + pull.replace("Lan", "Ông Hải"))


QUOTE = "Mai khép chiếc hộp trên bàn"
OTHER = "Không gian yên tĩnh."


def feedback(*, main="section-1", extra="Mai đi ra.", reason=QUOTE, choice=QUOTE, observation=None):
    draft = {
        "title": "Hộp",
        "logline": "Dọn nhà.",
        "sections": [
            {"title": "Ending", "content": QUOTE + ". " + extra},
            {"title": "Tone", "content": OTHER},
        ],
    }
    ctx = review_context(
        draft, None, {"idea": "Dọn nhà.", "constraints": [choice], "clarifications": []}, True
    )
    raw = checked_output_for_visible_card(ctx)
    raw["reviews"] = [
        {
            "decision_id": "constraint-0",
            "comparison": "aligned",
            "related_source": "none",
            "observation": observation
            or f"Tại thẻ {main} ghi rằng '{QUOTE}', điều này khớp với quyết định.",
            "suggestion": "",
        }
    ]
    for row in raw["decision_checks"]:
        row.pop("card_ids")
        row.update(
            draft_quote={"card_id": main},
            supporting_card_ids=[],
            draft_reason=reason,
            draft_comparison="aligned",
            suggestion_comparison="not_applicable",
        )
    return ctx, _card_review_schema(ctx, card_source=True).model_validate(raw)


@pytest.mark.parametrize("main,location", [("section-0", "card"), ("section-1", "thẻ")])
def test_render_only_the_grounded_text_and_keep_the_receipt(main, location):
    ctx, raw = feedback(
        main=main,
        observation=f"Ở {location} {main} ghi rằng '{QUOTE}', điều này khớp với quyết định.",
    )
    saved = deepcopy((raw.model_dump(), ctx))
    result = render_gemini_references(raw, ctx, english=False)
    (note,) = result.reviews
    check = result.decision_checks[-1]
    assert note.card_id == check.draft_quote.card_id == "section-0"
    assert check.card_ids == ["section-0"]
    assert note.observation == f"Ở đoạn này ghi rằng '{QUOTE}', điều này khớp với quyết định."
    validate_feedback_for_publication(note, result.decision_checks, ctx)
    resolved = resolve_secondary_quotes(result, ctx)
    assert revision_evaluation(resolved, ctx).passed is True
    assert saved == (raw.model_dump(), ctx)


def test_uncertain_observation_cannot_become_a_required_edit():
    ctx, raw = feedback(main="section-0", observation=f"Trong bản thảo, card section-0 chỉ ghi '{QUOTE}'.")
    selected = raw.decision_checks[-1]
    note = raw.reviews[0]
    note.comparison = selected.draft_comparison = "uncertain"
    note.suggestion = "Bổ sung lời giải thích."
    for check in raw.decision_checks:
        check.suggestion_comparison = "aligned"
    saved = deepcopy(raw.model_dump())
    rendered = render_gemini_references(raw, ctx, english=False)
    view = _observation_only(resolve_secondary_quotes(rendered, ctx), ctx)
    assert view is not None
    validate_feedback_for_publication(view.reviews[0], view.decision_checks, ctx)
    result = revision_evaluation(view, ctx)
    assert result.passed is None and not result.suggestions
    assert "đoạn này" in result.clarifications[0] and "section-" not in result.clarifications[0]
    assert saved == raw.model_dump()


@pytest.mark.parametrize(
    "changes",
    [
        {
            "observation": f"Không đúng. Tại thẻ section-1 ghi '{QUOTE}', điều này khớp với quyết định."
        },
        {"observation": f"Tại thẻ section-1 ghi '{QUOTE}', điều này không khớp với quyết định."},
        {"choice": "Không phải " + QUOTE},
        {"reason": QUOTE + " không đúng yêu cầu"},
        {"extra": QUOTE + "."},
        {"reason": "Đúng."},
        {"choice": "Mai đóng cửa."},
        {"main": "section-0-part-1"},
        {"reason": "Không đúng. " + QUOTE},
        {"observation": f"Thẻ section-1 và thẻ section-0 ghi '{QUOTE}'."},
        {"observation": f"Thẻ section-1-extra ghi '{QUOTE}'."},
        {"observation": f"Thẻ section-1 ghi '{QUOTE}' và 'Mai đi ra'."},
        {"observation": f"Thẻ section-1 ghi '{QUOTE}', nhưng không đúng."},
    ],
)
def test_no_rebinding_on_ambiguity_or_conflicting_claims(changes):
    ctx, raw = feedback(**changes)
    assert render_gemini_references(raw, ctx, english=False) is raw


def test_repaired_request_still_requires_consent_in_the_correct_scene():
    ctx = source(
        ASK + " Cô chuẩn bị máy, đợi bố đồng ý.", "Cảnh một kết khi " + SET, RULE + " " + END
    )
    rows = [scene(f"{ASKED} Ông Hải gật đầu. {OPEN} {SET}"), scene(ORDER)]
    assert "Đồng ý quá sớm" in outline_cut_problem(ctx, rows)
    rows[0].action = f"{ASKED} {OPEN} {SET}"
    assert not outline_cut_problem(ctx, rows)


@pytest.mark.parametrize(
    "change", ["focus", "advice", "extra_source", "mismatch", "negative", "wrong_label"]
)
def test_positive_recovery_does_not_redirect_an_edit_or_discard_a_conflict(change):
    ctx, raw = feedback()
    (note,) = raw.reviews
    check = raw.decision_checks[-1]
    if change == "focus":
        ctx["focus_card_ids"] = ["section-1"]
    elif change == "advice":
        note.suggestion = "Đổi cảnh."
    elif change == "extra_source":
        check.card_ids.append("section-0")
    elif change == "mismatch":
        note.comparison = check.draft_comparison = "mismatch"
    elif change == "negative":
        check.suggestion_comparison = "mismatch"
    else:
        note.observation = note.observation.replace("section-1", "section-0")
    assert render_gemini_references(raw, ctx, english=False) is raw

"""Keep the attempt and obstacle in one repair even if the attempt is absent."""
from types import SimpleNamespace

import pytest
from test_obstacle_timing import ENTRY, MOVE, RESULT, SETUP, STOP, TRIAL
from test_scene_review_anchors import project_client, proposal  # noqa: F401
from test_staging_scene_evidence import scene, source
from test_targeted_outline_repair import Model

from app.application.outline_cuts import cut_instructions, outline_cut_problem, scene_requirements
from app.application.outline_repair import targets
from app.application.scene_count import SceneCountConflict
from app.application.scene_suggestions import suggest_scenes


def repair(*parts, trial=TRIAL):
    ctx = source(trial, "Cảnh một kết khi Lan dừng dịch cuốn vở.")
    item = scene(" ".join((*parts, STOP)), "Lan, Hà")
    blocked = outline_cut_problem(ctx, [item])
    selected, message = targets(ctx, [item], {item.id: ""}, scene_requirements(ctx),
                                cut_instructions(ctx), [SimpleNamespace(verdict="FAIL")], blocked or "")
    return blocked, selected[0], message


@pytest.mark.parametrize("parts", [(ENTRY,), (ENTRY, MOVE), (ENTRY, SETUP, MOVE), (ENTRY, RESULT, MOVE)])
def test_retry_explains_both_steps_even_when_the_first_is_missing(parts):
    blocked, target, message = repair(*parts)
    assert blocked and target["scene"] == 1
    assert any(v["code"] == "order" and v["requirement"] == TRIAL for v in target["violations"])
    assert "sau lần thử" in message and "cuốn vở" in message and "điểm dừng" in message


def test_correct_effect_and_unrelated_requirements_are_left_alone():
    blocked, target, _ = repair(SETUP, ENTRY, MOVE, RESULT)
    assert not blocked and not any(v["code"] == "order" for v in target["violations"])
    _, target, _ = repair(ENTRY, trial="Lan mang cuốn vở đến.")
    assert not any(v["code"] == "order" for v in target["violations"])


@pytest.mark.parametrize("fixed", [False, True])
def test_single_retry_preserves_the_other_scene_and_still_requires_impact(proposal, fixed):  # noqa: F811
    trial = TRIAL.replace("Lan", "An").replace("Hà", "Bà Nhàn")
    setup = SETUP.replace("Hà", "Bà Nhàn")
    move, stop = MOVE.replace("Lan", "An"), STOP.replace("Lan", "An")
    first = f"{setup} {stop}"
    effect = RESULT.replace("tấm rèm", "tấm rèm của Bà Nhàn")
    retry = f"{move} {effect} {stop}" if fixed else f"{setup} {move} {stop}"
    other = "Bà Nhàn đóng cửa."
    engine = Model([first, other], [retry, "Bà Nhàn đi ra."])
    proposal.target_language = "vi"
    context = proposal.source_outline.source.context
    context.idea = trial
    context.constraints = ["Đúng hai cảnh.", "Cảnh một kết khi An dừng dịch cuốn vở.",
                           "Cảnh hai, Bà Nhàn đóng cửa."]
    if fixed:
        ready = suggest_scenes(proposal, engine, draft_config={}, review_uncertain=True)
        assert [s.action for s in ready.scenes] == [retry, other]
    else:
        with pytest.raises(SceneCountConflict):
            suggest_scenes(proposal, engine, draft_config={}, review_uncertain=True)
    initial, second = engine.sent
    assert "repair_targets" not in initial and second["preserve_scenes"] == [2]
    target, = second["repair_targets"]
    assert target["scene"] == 1 and trial in second["handoff_feedback"]
    assert any(v["code"] == "order" and v["requirement"] == trial for v in target["violations"])

"""Synthetic trials with an established light source and a later, visible effect."""
import pytest
from test_staging_scene_evidence import scene, source

from app.application.outline_cuts import outline_cut_problem
from app.application.scene_evidence import first_obstacle

TRIAL = "Lan thử dịch cuốn vở. Tấm rèm của Hà chắn ánh đèn."
SETUP = "Tấm rèm của Hà che khuất hoàn toàn ánh đèn."
ENTRY = "Lan mang cuốn vở đến."
MOVE = "Lan dịch cuốn vở sang trái."
RESULT = "Ánh đèn bị tấm rèm chặn lại khiến trang vở nằm trong bóng râm."
STOP = "Lan dừng dịch cuốn vở."


def check(*parts):
    ctx = source(TRIAL, "Cảnh một kết khi Lan dừng dịch cuốn vở.")
    return outline_cut_problem(ctx, [scene(" ".join((*parts, STOP)), "Lan, Hà")])


@pytest.mark.parametrize("result", [
    RESULT,
    RESULT.replace("chặn lại", "che khuất"),
    RESULT.replace("tấm rèm", "tấm rèm của Hà"),
    "Tấm rèm của Hà chắn ánh đèn làm cho cuốn vở chìm trong bóng tối.",
])
def test_effect_is_bound_to_the_moved_prop(result):
    text = f"{SETUP} {ENTRY} {MOVE} {result}"
    assert first_obstacle(text, TRIAL, "vở", (2, 4))[0] == 3
    assert not check(SETUP, ENTRY, MOVE, result)


def test_passive_consequence_also_works_without_an_establishing_shot():
    effect = RESULT.replace("tấm rèm", "tấm rèm của Hà")
    assert not check(ENTRY, MOVE, effect)
    assert check(ENTRY, effect, MOVE)


@pytest.mark.parametrize("result", [
    "", SETUP, "Ánh đèn bị tấm rèm chặn lại.",
    RESULT.replace("trang vở", "trang báo"),
    RESULT.replace("trang vở", "trang vở khác"),
    RESULT.replace("tấm rèm", "tấm rèm của Tú"),
    RESULT.replace("tấm rèm", "tấm rèm khác"),
    RESULT.replace("tấm rèm", "vách gỗ"),
    RESULT.replace("Ánh đèn", "Ánh nắng"),
    RESULT.replace("bị", "không bị"),
    RESULT.replace("chặn lại", "có thể chặn lại"),
    RESULT.replace("nằm", "chưa nằm"),
    RESULT.replace("nằm", "sẽ nằm"),
    RESULT.replace(".", "?"),
    "Nếu trời tối, " + RESULT,
    "Hà nói “" + RESULT + "”",
    "Ánh đèn bị tấm rèm chặn lại. Trang vở nằm trong bóng râm.",
    "Tấm rèm bị ánh đèn chặn lại khiến trang vở nằm trong bóng râm.",
])
def test_background_cannot_supply_missing_or_contradictory_evidence(result):
    assert check(SETUP, ENTRY, MOVE, result)


@pytest.mark.parametrize("early", [
    "Tấm rèm của Hà che khuất ánh đèn khiến trang vở nằm trong bóng tối.",
    "Tấm rèm của Hà che trang vở.", "Trang vở bị tấm rèm che.",
    "Tấm rèm của Tú chắn ánh đèn.", "Tấm rèm của Hà che khuất ánh nắng.",
    "Tấm rèm của Hà chắn ánh đèn, bóng tối phủ lên trang vở.",
])
def test_actual_early_impact_or_a_different_source_cannot_be_skipped(early):
    assert check(early, ENTRY, MOVE, RESULT)


@pytest.mark.parametrize("move", [
    "", "Hà dịch cuốn vở.", "Lan chưa dịch cuốn vở.", "Lan dịch tờ báo.",
])
def test_impact_cannot_replace_an_attempt_by_the_right_actor(move):
    assert check(SETUP, ENTRY, move, RESULT)


def test_no_early_or_ambiguous_effect_can_be_overridden():
    assert check(SETUP, ENTRY, RESULT, MOVE, RESULT)
    assert check(SETUP, ENTRY, "Hà kéo tấm rèm khác.", MOVE, RESULT)
    assert check(ENTRY, SETUP, MOVE, RESULT)
    assert check(SETUP, ENTRY, MOVE, "Lan đổi sang cuốn vở khác.", RESULT)
    assert check(SETUP, ENTRY, "Trang vở đã nằm trong bóng tối.", MOVE, RESULT)
    assert check(SETUP, ENTRY, "Lan lấy cuốn vở khác.", MOVE, RESULT)
    assert check(SETUP, ENTRY, "Hà kéo rèm của Tú.", MOVE, RESULT)
    assert check(SETUP, ENTRY, MOVE, STOP, RESULT)


def test_search_still_requires_a_visible_result_and_the_authored_cut():
    ctx = source("Mai mang bình ra sân thử tìm chỗ đặt. Mái hiên chắn vệt sáng.",
                 "Cảnh một kết khi Mai dừng dời bình.")
    beginning = ("Mái hiên che vệt sáng. Mai mang bình ra sân. "
                 "Mai thử tìm chỗ đặt. Mai dời chiếc bình sang trái.")
    consequence = "Vệt sáng bị mái hiên chặn lại khiến chiếc bình nằm trong vùng tối."
    stop = "Mai dừng dời bình."

    def issue(result, end=stop):
        return outline_cut_problem(ctx, [scene(f"{beginning} {result} {end}", "Mai, Hà")])

    assert not issue(consequence)
    assert issue("Mái hiên chắn vệt sáng.")
    assert issue(consequence.replace("chiếc bình", "trang bình"))
    assert issue(consequence, "")
    assert issue(consequence, stop + " Mai ra về.")

"""Vải đầu mùa: preserve the last visible beat and the author's exact line."""
from types import SimpleNamespace

import pytest

from app.application.outline_cuts import outline_cut_problem
from app.application.scene_suggestions import _complete_cue
from app.application.screenplay_composition import SceneSourceConflict
from app.application.short_film_beats import _split_closing
from app.application.story_turns import _closed_ending
from test_multiscene_writing import proposal
from test_outline_handoff_cues import LINE as QUESTION, ROLE, START, completed, project_client  # noqa: F401
from test_scene_dialogue_timing import deliver
from test_staging_scene_evidence import scene, source

LINE = "Ngồi xuống ăn với mẹ đi."
CAST = ["Huy", "Mẹ"]
FIRST = "Huy đặt hai túi lên bàn rồi xoa vết hằn đỏ trên tay."
PULL = "Mẹ thấy vết hằn, kéo ghế bên cạnh mình"
CUE = f"{PULL} và nói"
LOCK = f'Câu thoại duy nhất do mẹ nói nguyên văn “{LINE}”. Cắt ngay sau câu này.'


def ending(before, cue=CUE):
    authored = f'{cue} “{LINE}”'
    plan = SimpleNamespace(resolution=before, final_image=f'Mẹ nói “{LINE}”')
    return _closed_ending(plan, LINE, [FIRST + " " + authored, LOCK])


@pytest.mark.parametrize("join", [", mẹ nhìn thấy vết hằn và kéo ghế bên cạnh.",
                                  ". Mẹ kéo ghế bên cạnh mình.", ". Mẹ kéo ghế."])
def test_plan_keeps_the_setup_and_only_one_chair_pull(join):
    assert ending(FIRST[:-1] + join) == f'{FIRST} {CUE} “{LINE}”'


@pytest.mark.parametrize("prior", ["Huy kéo ghế bên cạnh mình.", "Mẹ kéo ghế sang trái.",
                                   "Mẹ kéo ghế lần nữa.", "Mẹ kéo ghế rồi ngồi xuống.",
                                   "Mẹ chưa kéo ghế.", "Mẹ kéo ghế. Huy mở túi."])
def test_other_actors_directions_and_distinct_actions_survive(prior):
    assert ending(prior).startswith(prior + " ")


@pytest.mark.parametrize("gesture,join", [(PULL, " và "), ("Mẹ kéo ghế bên cạnh mình", " rồi "),
                                          ("Mẹ kéo ghế", ", rồi ")])
def test_complete_then_split_matches_an_already_quoted_scene(gesture, join):
    cue = f"{FIRST} {gesture}{join}nói"
    quoted = f'{cue}: “{LINE}”.'
    assert _complete_cue(cue, "Mẹ", LINE, CAST, [LOCK]) == quoted
    actions, line = _split_closing(quoted, LINE, CAST, [LOCK])
    assert actions == [FIRST, gesture + "."]
    assert (line.speaker, line.text) == ("Mẹ", LINE)


@pytest.mark.parametrize("cue", [
    "Mẹ kéo ghế rồi Huy nói", "Mẹ kéo ghế và con nói", "Huy kéo ghế rồi nói",
    "Mẹ không kéo ghế rồi nói", "Mẹ định kéo ghế rồi nói", "Mẹ kéo ghế rồi hỏi",
    "Mẹ kéo ghế rồi đứng lên và nói", "Mẹ kéo ghế rồi nói với người lạ",
])
def test_cannot_reassign_the_line_or_swallow_another_action(cue):
    assert _complete_cue(cue, "Mẹ", LINE, CAST, [LOCK]) is None
    with pytest.raises(SceneSourceConflict):
        _split_closing(f'{cue}: “{LINE}”.', LINE, CAST, [LOCK])


@pytest.mark.parametrize("source, cast", [
    (f'{CUE} “{LINE}”', CAST), (f'Mẹ nói: “{LINE}”', CAST), (LOCK, CAST + ["Lan"]),
])
def test_model_cannot_change_both_the_speaker_field_and_the_action(source, cast):
    assert _complete_cue("Huy kéo ghế rồi nói", "Huy", LINE, cast, [source]) is None


def test_keep_an_authored_second_chair_pull():
    source = f'Mẹ kéo ghế. {CUE} “{LINE}”'
    plan = SimpleNamespace(resolution="Mẹ kéo ghế.", final_image=f'Mẹ nói “{LINE}”')
    assert _closed_ending(plan, LINE, [source, LOCK]) == source


def test_keep_detail_only_in_resolution():
    prior = "Mẹ thấy vết hằn, kéo ghế bên cạnh mình."
    assert ending(prior, "Mẹ kéo ghế rồi nói").startswith(prior)


def test_reserved_question_survives_outline_api_and_split(project_client, monkeypatch):
    last = f"{START} Bà Lan kéo ghế rồi hỏi Hà"
    action = completed(project_client, monkeypatch, last)
    assert action == f'{last}: “{QUESTION}”.'
    beats, line = _split_closing(action, QUESTION, ["Bà Lan", "Hà"], ROLE)
    assert beats == [START, "Bà Lan kéo ghế."]
    assert (line.speaker, line.text) == ("Bà Lan", QUESTION)


def test_two_scene_handoff_with_the_approved_change_of_approach():
    road = "Huy đạp xe. Hai túi vải kéo lệch ghi đông. Huy xuống xe và dắt xe, bánh trước lăn thẳng."
    brief = source(f'{road} {FIRST} {CUE} “{LINE}”', "Phim ngắn 120 giây, đúng hai cảnh.", LOCK)
    final = _complete_cue(f"{FIRST} {CUE}", "Mẹ", LINE, CAST, [brief.idea, *brief.constraints])
    assert final == f'{FIRST} {CUE}: “{LINE}”.'
    scenes = [scene(road, "Huy"), scene(final, "Huy, Mẹ")]
    assert outline_cut_problem(brief, scenes) is None


def test_speech_must_not_swallow_extra_action_before_the_locked_quote():
    with pytest.raises(SceneSourceConflict):
        _split_closing(f'{CUE} rồi quay đi: “{LINE}”.', LINE, CAST, [LOCK])


def test_reject_a_reply_after_the_cut():
    with pytest.raises(SceneSourceConflict):
        _split_closing(f'{CUE}: “{LINE}”. Huy gật đầu.', LINE, CAST, [LOCK])


def test_timed_writer_preserves_plan_order_and_exact_stop():
    last = ending(FIRST[:-1] + ", mẹ nhìn thấy vết hằn và kéo ghế bên cạnh.")
    p = proposal(dict(
        title="Vải đầu mùa", idea=f'{FIRST} {CUE} “{LINE}”', language="vi", origin="ai_proposal",
        constraints=["Phim ngắn 120 giây, đúng hai cảnh.", LOCK],
        scenes=[dict(title="Trên đường", characters="Huy", action="Huy dắt xe về."),
                dict(title="Bếp", characters="Huy, Mẹ", action=last)],
    ), 1)
    original = p.model_dump()
    blocks, _, _ = deliver(p, [], [])
    assert original == p.model_dump()
    assert [(b.speaker, b.text) for b in blocks if b.kind == "dialogue"] == [("Mẹ", LINE)]
    assert blocks[-1].kind == "dialogue"
    visible = " ".join(b.text for b in blocks[:-1])
    assert visible.index(FIRST) < visible.index(PULL)
    assert visible.count("kéo ghế") == 1 and "nói" not in visible

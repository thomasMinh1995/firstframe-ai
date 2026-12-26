"""Verify both the chosen scene and the join after assembly, including restart."""
import json
from uuid import uuid4

import pytest
from test_draft_runs import begin, drafting, project_client  # noqa: F401
from test_scene_review_anchors import proposal  # noqa: F401
from test_staging_scene_evidence import source

from app.api.schemas.scenes import Scene
from app.application import draft_workflow as flow, scene_suggestions as suggestions
from app.application.ai_provider import ProviderMetadata, StructuredResult
from app.application.outline_cuts import outline_cut_problem
from app.application.scene_count import SceneCountConflict


def row(line, time=""):
    return Scene(id=str(uuid4()), action=line, title="Gác", characters="Trúc, Bình", time=time)


JOIN = "Hai cảnh nối tiếp ngay lập tức."
CLOSED = "Hộp vẫn đóng."
OPEN = "Trúc mở hộp."


@pytest.mark.parametrize("left,right", [
    (OPEN, CLOSED), ("Trúc đậy hộp.", "Chiếc hộp vẫn mở."),
    ("Trúc đặt lọ lên bàn.", "Lọ vẫn nằm trên ghế."),
    ("Trúc giữ lọ.", "Bình vẫn cầm lọ."), ("Trúc nhấc lọ.", "Lọ vẫn nằm trên ghế."),
    (OPEN, "Nắng nhạt. Hộp vẫn đóng kín."), ("Bình đóng hộp.", "Hộp còn mở."),
    ("Bình đặt lọ lên bàn gỗ.", "Lọ vẫn nằm trên ghế đẩu."),
])
def test_wrong_entry_belongs_to_next_scene(left, right):
    ctx, rows = source(JOIN), [row(left), row(right)]
    assert not outline_cut_problem(ctx, rows, target=1)
    issue = outline_cut_problem(ctx, rows, target=2)
    assert issue and issue.startswith("Cảnh 2") and "cảnh 1" in issue
    assert outline_cut_problem(ctx, rows) == issue


@pytest.mark.parametrize("end,start", [
    (OPEN, "Bình đóng hộp."), (OPEN, "Hộp thư vẫn đóng."), (OPEN, "Hộp vẫn mở."),
    (OPEN, "Bình đóng hộp. Hộp vẫn đóng."), (OPEN, "Hộp vẫn chưa đóng."),
    ("Trúc mở hộp. Bình đóng hộp.", CLOSED), ("Trúc sẽ mở hộp.", CLOSED),
    ("Trúc nói: “Mở hộp.”", CLOSED), ("Trúc nhấc lọ rồi đặt lọ lên ghế.", "Lọ vẫn nằm trên ghế."),
    ("Trúc giữ lọ.", "Trúc vẫn cầm lọ."), ("Trúc giữ lọ.", "Bình vẫn cầm lọ hoa."),
])
def test_compatible_or_unrelated_entries(end, start):
    assert not outline_cut_problem(source(JOIN), [row(end), row(start)])


def test_time_change_requires_an_explicit_continuity_constraint():
    pair = [row(OPEN, "Sáng"), row("Trúc ngồi xuống.", "Đêm")]
    assert not outline_cut_problem(source("Hai cảnh cách một ngày."), pair)
    assert not outline_cut_problem(source("Không diễn ra cùng một thời điểm."), pair)
    assert outline_cut_problem(source(JOIN), pair)
    pair[1].time = ""
    assert not outline_cut_problem(source(JOIN), pair)


class Attempt:
    metadata = ProviderMetadata("fixture", "story")

    def __init__(self, first, second):
        self.frames, self.sent = [first, second], []

    def request_structured(self, request):
        self.sent.append(json.loads(request.input_text))
        values = [row(line).model_dump(exclude={"id", "staging_choices", "viewer_intent", "keep_or_avoid"})
                  for line in self.frames[len(self.sent)-1]]
        return StructuredResult(request.response_model(scenes=values), "story")


def test_retry_checks_changed_exit_against_kept_entry(proposal):
    proposal.source_outline.source.context.constraints = [JOIN, "Cảnh một. Trúc mở hộp."]
    sender = Attempt(["Trúc nhìn Bình.", CLOSED], [OPEN, "Trúc nhìn Bình."])
    with pytest.raises(SceneCountConflict, match="Cảnh 2"):
        suggestions.suggest_scenes(proposal, sender)
    assert sender.sent[1]["preserve_scenes"] == [2]
    assert len(sender.sent) == 2


def test_retry_does_not_certify_empty_evidence(proposal):
    proposal.source_outline.source.context.constraints = [JOIN, "Cảnh một. Trúc mở hộp."]
    sender = Attempt(["Trúc ngồi.", "…"], [OPEN, "Bình nhìn Trúc."])
    ready = suggestions.suggest_scenes(proposal, sender)
    assert not sender.sent[1].get("preserve_scenes")
    assert ready.scenes[-1].action == "Bình nhìn Trúc."


def test_raw_candidate_does_not_turn_into_assembled_candidate(proposal, monkeypatch):
    reference = []
    monkeypatch.setattr(suggestions, "milestone", lambda stage, **kw:
                        reference.append(kw["value"]) if stage == "outline_raw" else None)
    proposal.source_outline.source.context.constraints = [JOIN, "Cảnh hai. Trúc mở hộp."]
    sender = Attempt(["Trúc nhìn Bình.", "Bình ngồi."], ["Bình đi.", OPEN])
    ready = suggestions.suggest_scenes(proposal, sender)
    assert sender.sent[1]["preserve_scenes"] == [1]
    assert reference[1][0].action == "Bình đi."
    assert ready.scenes[0] == reference[0][0] and reference[1][0].id != ready.scenes[0].id


def test_reusing_received_outline_after_interruption_retains_ids(drafting, monkeypatch):
    client, providers, _, _, url, _ = begin(drafting)
    ids, suggest = [], flow.suggest_scenes

    def pause(*args, **kwargs):
        result = suggest(*args, **kwargs)
        ids.append([row.id for row in result.scenes])
        if len(ids) == 1:
            raise RuntimeError("interrupted before saving the approved outline")
        return result

    monkeypatch.setattr(flow, "suggest_scenes", pause)
    for expected in ("partial", "ready"):
        rev = client.get(url).json()["candidate_revision"]
        assert client.post(url + "/continue", json={"candidate_revision": rev}).status_code == 200
        assert client.get(url).json()["status"] == expected
    assert len(providers[1].requests) == 1
    assert ids[0] == ids[1] and len(set(ids[1])) == len(ids[1])
    assert not any(i in str(providers[1].requests) for i in ids[0])


@pytest.mark.parametrize("edit", ["position", "count", "author", "duration", "approved", "revision"])
def test_refuse_stale_or_moved_slots(proposal, edit):
    from app.application.scene_assembly import source_digest, verify

    before = row("Trúc nhìn Bình.")
    proposal.source_outline.source.context.constraints = [JOIN]
    data, links = {"target_scene_seconds": [63, 79]}, {before.id: "Sang gác."}
    checked = verify(proposal, data, [before, row("Bình ngồi.")], links, 1)
    assert checked.verdict == "PASS"
    bound = source_digest(proposal, data, 2)
    assert checked.restore(bound, 1) == (before, links[before.id])
    if edit == "author":
        proposal.source_outline.source.context.constraints.append("Đến trưa.")
    if edit == "approved":
        proposal.source_outline.scene_budgets[before.id] = 64
    if edit == "duration":
        data["target_scene_seconds"] = [62, 80]
    if edit == "revision":
        proposal.source_revision += 1
    with pytest.raises(SceneCountConflict):
        checked.restore(source_digest(proposal, data, 3 if edit == "count" else 2), 2 if edit == "position" else 1)


@pytest.mark.parametrize("line,verdict", [
    ("Trúc ngồi.", "FAIL"), ("Cô mở hộp.", "UNCERTAIN"), ("Trúc mở hộp.", "PASS"),
])
def test_unknown_holder_cannot_be_selected_as_the_good_neighbor(proposal, line, verdict):
    from app.application.scene_assembly import verify

    proposal.source_outline.source.context.constraints = ["Cảnh một. Trúc mở hộp."]
    item = row(line)
    result = verify(proposal, {}, [item], {item.id: ""}, 1)
    assert result.verdict == verdict
    if verdict != "PASS":
        with pytest.raises(SceneCountConflict):
            result.restore(result.source, 1)


def test_two_independent_faults_never_preserve_each_other(proposal):
    proposal.source_outline.source.context.constraints = [JOIN, "Cảnh một. Trúc mở hộp.", "Cảnh hai. Bình mở tủ."]
    sender = Attempt(["Bình mở hộp.", "Trúc mở tủ."], [OPEN, "Bình mở tủ."])
    ready = suggestions.suggest_scenes(proposal, sender)
    assert [s.action for s in ready.scenes] == [OPEN, "Bình mở tủ."]
    assert not sender.sent[1].get("preserve_scenes")


def test_visible_state_needs_no_second_actor_and_survives_holding():
    right = row(CLOSED)
    right.characters = ""
    assert outline_cut_problem(source(JOIN), [row(OPEN), right])
    assert outline_cut_problem(source(JOIN), [row(OPEN + " Bình cầm hộp."), row(CLOSED)])
    assert not outline_cut_problem(source(JOIN), [row(OPEN + " Bình đậy hộp."), right])


@pytest.mark.parametrize("mode", ["append", "develop"])
def test_single_change_rechecks_only_the_adjacent_joins(proposal, mode):
    proposal.source_outline.source.context.constraints = ["Các cảnh nối tiếp ngay lập tức."]
    first, last = row("Bình ngồi."), row(CLOSED)
    proposal.source_outline.scenes = [first, last]
    proposal.mode, proposal.target_scene_id = mode, first.id
    sender = Attempt([OPEN], ["Trúc nhìn hộp."])
    ready = suggestions.suggest_scenes(proposal, sender)
    assert len(sender.sent) == 2 and ready.scenes[0].action == "Trúc nhìn hộp."
    assert proposal.source_outline.scenes[-1] == last


@pytest.mark.parametrize("position", [0, 1])
def test_writer_rechecks_the_actual_adjacent_blocks(proposal, position):
    from app.api.schemas.projects import Screenplay, ScreenplayProposal
    from app.application.screenplay_writing import WriterSequenceError, write_scene
    from test_screenplay_writing import WritingProvider
    from test_writer_action_sequence import output

    outline = proposal.source_outline
    outline.source.context.constraints = [JOIN]
    outline.scenes = [row("Trúc ngồi."), row("Bình ngồi.")]
    scripts = [dict(id=str(uuid4()), source_scene_id=s.id, heading=s.title) for s in outline.scenes]
    lines = [OPEN, CLOSED]
    scripts[1-position]["blocks"] = [dict(id=str(uuid4()), kind="action", text=lines[1-position])]
    script = Screenplay(id=str(uuid4()), version=1, source_revision=1, source_outline=outline, scenes=scripts)
    command = ScreenplayProposal(id=str(uuid4()), created_at="QA", source_revision=1, source_content="old",
                                 source_screenplay=script, source_outline=outline, prompt_version="qa",
                                 target_scene_id=script.scenes[position].id)
    engine = WritingProvider()
    engine.output = output([lines[position]], "Gác")
    with pytest.raises(WriterSequenceError) as error:
        write_scene(command, engine, draft_config={})
    engine.output = output(["Trúc ngồi."], "Gác")
    assert write_scene(command, engine, repair=error.value, draft_config={}).status == "ready"
    assert len(engine.requests) == 2 and not script.scenes[position].blocks

@pytest.mark.parametrize("line,expected", [
    ("Trúc nhìn Bình.", "FAIL"), ("Trúc bảo Bình: “Đưa thư đi.”", "FAIL"),
    ("Bình đưa thư cho Trúc.", "FAIL"), ("Trúc trao vé cho Bình.", "FAIL"),
    ("Trúc định đưa thư cho Bình.", "FAIL"), ("Cô đưa thư cho Bình.", "UNCERTAIN"),
    ("Trúc cúi đầu rồi đưa lá thư cho Bình.", "PASS"), ("Trúc trao thư cho Bình.", "PASS"),
    ("Trúc đưa cho Bình một lá thư.", "PASS"), ("Trúc nhắc lại việc đưa thư cho Bình.", "FAIL"),
    ("Trúc đưa thư cho Bình để bạn đọc.", "PASS"),
])
def test_named_transfer_requires_both_roles_before_reuse_or_writer(proposal, line, expected):
    from types import SimpleNamespace
    from app.application.scene_sequence import SequenceViolation
    from app.application.screenplay_writing import _scene_order_error

    outline = proposal.source_outline
    outline.source.context.constraints = ["Cảnh một. Trúc đưa thư cho Bình."]
    item = row(line)
    outline.scenes = [item]
    assert bool(outline_cut_problem(outline.source.context, [item])) == (expected != "PASS")
    from app.application.scene_assembly import verify
    assert verify(proposal, {}, [item], {item.id: ""}, 1).verdict == expected
    target = SimpleNamespace(source_scene_id=item.id)
    script = SimpleNamespace(source_outline=outline)
    replacement = SimpleNamespace(heading="", blocks=[SimpleNamespace(kind="action", text=line)])
    if expected == "PASS":
        assert not _scene_order_error(script, target, replacement)
    else:
        with pytest.raises(SequenceViolation) as error:
            _scene_order_error(script, target, replacement)
        assert error.value.verdict == expected

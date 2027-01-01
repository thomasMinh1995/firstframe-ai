"""Keep physical beats, cited evidence and real elapsed estimates independent."""
import pytest
from test_critic_optional_advice import critic
from test_scene_development import basket
from test_staging_scene_evidence import scene, source
from test_timed_scene_development import run

from app.application.outline_cuts import outline_cut_problem
from app.application.outline_repair import retry_input
from app.application.review_failure import ReviewEvidenceError
from app.application.scene_suggestions import align_generated_hand_stop
from app.application.text_integrity import damaged_field

STOP = "kệ đã đứng vững trong phòng và hai người buông tay"
SAME = "Giữ cùng kệ gỗ trong hai cảnh."
START = "Lan và ông Hải cùng nâng kệ gỗ sồi. "
PLACE = "Hai người bước qua cửa và đặt kệ gỗ sồi đứng vững trong phòng và hai người buông tay."


@pytest.mark.parametrize("retry", [False, True])
def test_keep_the_placement_when_aligning_a_shared_cut(retry):
    row = scene(START + PLACE)
    align_generated_hand_stop(row, [STOP], [SAME], retry=retry)
    assert row.action.startswith(START + "Hai người bước qua cửa và đặt kệ gỗ sồi")
    assert row.action.count("đặt") == 1
    assert row.action.endswith("Kệ đã đứng vững trong phòng và hai người buông tay.")
    assert not outline_cut_problem(source(SAME, "Dừng khi " + STOP + "."), [row])


@pytest.mark.parametrize("line", [PLACE.replace("gỗ", "sắt"), PLACE.replace("đặt", "chưa đặt"),
                                  PLACE + " Lan đi ra.", PLACE.replace("phòng", "sân"), PLACE[:-1] + "?"])
def test_never_replace_wrong_or_unfinished_work(line):
    row = scene(START + line)
    align_generated_hand_stop(row, [STOP], [SAME], retry=True)
    assert row.action == START + line


@pytest.mark.parametrize("word", ["bå", "bå", "thøng"])
def test_malformed_vietnamese_word_is_not_preserved(word):
    row = scene(f"Lan đi tới căn {word}.")
    author = ["Lan ngồi trong bếp."]
    assert damaged_field(row, "", author)[0] == "action"
    assert not damaged_field(row, "", author + [row.action])
    assert not damaged_field(scene("Lan gặp Åsa."), "", author)


def test_repair_distinguishes_direction_from_order():
    item = {"scene": 2, "violations": [{"code": "movement_direction",
            "requirement": "An chuyển hộp rồi kéo xe về phía trái.", "evidence": "An kéo xe sang phải."}]}
    data = {"repair_targets": [item], "handoff_feedback": "Kiểm tra hướng."}
    retry = retry_input(data, [])
    assert "về phía trái" in retry["handoff_feedback"]
    assert "sang phải" not in retry["handoff_feedback"]
    assert data["handoff_feedback"] == "Kiểm tra hướng."


def test_budget_is_guidance_not_a_fabricated_duration():
    result, request, data = run(basket())
    assert "còn thiếu" in request.instructions and "giây diễn" in request.instructions
    assert result.parameters["scene_timing"]["short_by"] > 0
    assert result.parameters["performance"]["retained"] == 0
    assert data["approved_beats"][-1]["reaction_slots"] <= 1


@pytest.mark.parametrize("key", ["section-1", "section-0"])
def test_no_unverified_approval_or_internal_reference(key):
    def edit(review, checks):
        review.update(observation=f"Trong thẻ {key}, lời thoại phù hợp với yêu cầu.", comparison="aligned")
        checks[1].update(draft_quote={"card_id": "section-1"}, draft_comparison="aligned")
    if key != "section-1":
        with pytest.raises(ReviewEvidenceError):
            critic(edit=edit, suggestion="")
        return
    result = critic(edit=edit, suggestion="")
    assert result.passed is not True
    assert all("section-" not in f.message for f in result.findings)


def test_locked_line_survives_a_request_to_add_a_form_of_address(monkeypatch):
    import test_critic_optional_advice as fixture
    from test_critic_locked_dialogue import CUT

    context = fixture.review_context

    def with_cut(draft, previous, author, vietnamese):
        return context(draft, previous, dict(author, constraints=[fixture.RULE, CUT]), vietnamese)

    def edit(review, checks):
        review.update(observation="Chưa rõ cách xưng hô trong câu hỏi.")
        checks[1].update(draft_quote={"card_id": "section-1"}, draft_reason="Chưa thể hiện cách xưng hô.")
        checks.append(fixture.decision("constraint-1", "section-1", fixture.LINE, "aligned"))

    monkeypatch.setattr(fixture, "review_context", with_cut)
    result = critic(edit=edit, suggestion="Bổ sung cách gọi ở lời thoại cuối.")
    note, = result.revision_notes
    assert not note.suggestion and note.comparison == "uncertain"
    assert note.targets[0].quote == fixture.LINE and result.passed is None


@pytest.mark.parametrize("explicit", [True, False])
def test_scene_count_alone_does_not_forbid_a_supporting_action(monkeypatch, explicit):
    import test_critic_optional_advice as fixture

    context = fixture.review_context
    rule = "Phim đúng hai cảnh." + (" Không được gấp bản đồ." if explicit else "")

    def with_count(draft, previous, author, vietnamese):
        return context(draft, previous, dict(author, constraints=[rule]), vietnamese)

    def edit(review, checks):
        review.update(card_id="section-0", observation="Có hành động phụ tại thẻ section-0.", comparison="mismatch")
        checks[1].update(card_ids=["section-0"], draft_quote={"card_id": "section-0"},
                         draft_reason="Bình gấp tấm bản đồ ở thẻ section-0.", draft_comparison="mismatch")

    monkeypatch.setattr(fixture, "review_context", with_count)
    tip = "Bỏ chi tiết Bình gấp tấm bản đồ ở thẻ section-0."
    if explicit:
        with pytest.raises(ReviewEvidenceError):
            critic(edit=edit, suggestion=tip)
        return
    result = critic(edit=edit, suggestion=tip)
    note, = result.revision_notes
    assert result.passed is None and not note.suggestion and note.observation.endswith("?")

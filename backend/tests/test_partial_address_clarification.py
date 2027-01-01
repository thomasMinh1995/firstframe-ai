"""A general request for dialogue cannot turn partial address evidence into a PASS."""
import pytest

import test_critic_optional_advice as fixture
from app.application.review_failure import ReviewEvidenceError
from test_critic_locked_dialogue import CUT

RULE = "Bình gọi cha là “ba”, ông xưng “ba” và gọi Bình là “con”."
OBS = "Chưa có lời thoại thể hiện cách xưng hô giữa hai cha con để kiểm tra “ba” và “con”."
TIP = "Bổ sung lời thoại thể hiện cách xưng hô giữa hai cha con cho đúng yêu cầu."


def run(monkeypatch, tip=TIP, *, observation=OBS, edit=None, extra=None):
    original = fixture.review_context
    constraints = [RULE, CUT] + ([extra] if extra else [])

    def context(draft, previous, author, vietnamese):
        return original(draft, previous, dict(author, constraints=constraints), vietnamese)

    def prepare(review, checks):
        review.update(observation=observation)
        for i in range(1, len(constraints)):
            checks.append(fixture.decision(f"constraint-{i}", "section-1", fixture.LINE, "aligned"))
        if edit:
            edit(review, checks)

    monkeypatch.setattr(fixture, "review_context", context)
    calls = []
    try:
        return fixture.critic(suggestion=tip, edit=prepare, calls=calls)
    finally:
        assert calls == ["evaluation"]


@pytest.mark.parametrize("tip", [TIP, "Thêm lời thoại để làm rõ cách xưng hô."])
def test_only_a_grounded_question_is_published(monkeypatch, tip):
    artifact = run(monkeypatch, tip)
    note, = artifact.revision_notes
    finding, = artifact.findings
    assert artifact.passed is None and note.comparison == "uncertain"
    assert note.observation.endswith("?") and "xưng hô" in note.observation
    assert note.suggestion == "" and note.targets[0].quote == fixture.LINE and note.decision_quote == RULE
    assert finding.criterion_id == "clarification-1"
    assert note.observation in finding.message and tip not in finding.message and OBS not in finding.message


@pytest.mark.parametrize("tip", [
    TIP + " Đổi câu cuối thành “Khi nào về?”",
    TIP + " Để Bình trả lời.",
    TIP + " Cho Bình nói câu cuối.",
    TIP + " Thêm một cái nhìn sau câu hỏi.",
    "Bổ sung lời thoại cuối để làm rõ cách xưng hô.",
    "Thêm lời thoại để làm rõ cách xưng hô sau câu cuối.",
])
def test_never_discard_a_directed_edit(monkeypatch, tip):
    with pytest.raises(ReviewEvidenceError) as error:
        run(monkeypatch, tip)
    assert error.value.code == "unsafe_suggestion"


@pytest.mark.parametrize("edit", [
    lambda r, c: c[1].update(card_ids=["section-0"]),
    lambda r, c: c[1].update(draft_quote="Mấy giờ con về?"),
    lambda r, c: c[0].update(card_ids=["section-1"]),
    lambda r, c: c[0].update(draft_quote="Không có trong bản thảo."),
    lambda r, c: c[1].update(suggestion_comparison="mismatch"),
    lambda r, c: c[2].update(draft_comparison="mismatch"),
    lambda r, c: r.update(related_card_id="section-0"),
    lambda r, c: r.update(observation=OBS.replace("ba", "bố")),
    lambda r, c: r.update(observation=OBS + " Để Bình trả lời."),
    lambda r, c: r.update(comparison="mismatch"),
])
def test_missing_or_contradictory_evidence_is_not_repaired(monkeypatch, edit):
    with pytest.raises(ReviewEvidenceError):
        run(monkeypatch, edit=edit)


def test_no_speech_choice_still_wins(monkeypatch):
    with pytest.raises(ReviewEvidenceError) as error:
        run(monkeypatch, extra="Không thoại.")
    assert error.value.code == "unsafe_suggestion"


@pytest.mark.parametrize("suffix", [
    " Để Bình trả lời.", " Cho Bình nói câu cuối.", " Đổi câu cuối.", " Thêm cử chỉ sau câu hỏi.",
])
def test_referenced_card_cannot_hide_an_edit_before_quote_resolution(monkeypatch, suffix):
    def reference(review, checks):
        checks[1].update(draft_quote={"card_id": "section-1"}, draft_reason="Chưa thể hiện cách xưng hô.")

    with pytest.raises(ReviewEvidenceError) as error:
        run(monkeypatch, "Bổ sung cách gọi ở lời thoại cuối." + suffix,
            observation="Chưa rõ cách xưng hô trong câu hỏi.", edit=reference)
    assert error.value.code == "unsafe_suggestion"


def test_instruction_in_the_observation_is_not_a_missing_term(monkeypatch):
    with pytest.raises(ReviewEvidenceError):
        run(monkeypatch, observation=OBS.rstrip(".") + ", cho Bình nói câu cuối.")

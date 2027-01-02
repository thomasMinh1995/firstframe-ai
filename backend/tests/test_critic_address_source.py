"""One-sided speech is not a requirement to write a reply."""
import pytest

import test_critic_optional_advice as fixture
from app.application.review_failure import ReviewEvidenceError
from app.application.workflow import card_review_guidance
from test_partial_address_clarification import run

OBS = "Trong thẻ section-1, ông Hải hỏi Bình nhưng không thể hiện cách xưng hô cụ thể giữa hai cha con trong lời thoại."
TIP = "Bổ sung hoặc làm rõ lời thoại để đảm bảo xưng hô đúng yêu cầu."


def reference(review, checks):
    checks[1].update(draft_quote={"card_id": "section-1"})


@pytest.mark.parametrize("prefix", ["Trong thẻ section-1, ", "Trong bản thảo hiện tại ở thẻ section-1, ", ""])
def test_ask_from_spoken_evidence_even_without_quoted_terms(monkeypatch, prefix):
    source = prefix + OBS.split(", ", 1)[1]
    result = run(monkeypatch, TIP, observation=source, edit=reference)
    note, = result.revision_notes
    finding, = result.findings
    assert result.passed is None and note.comparison == "uncertain"
    assert note.targets[0].quote == fixture.LINE and not note.suggestion
    assert note.observation.endswith("?") and "xưng hô" in note.observation
    assert finding.criterion_id == "clarification-1" and note.observation in finding.message
    assert all(text not in finding.message for text in ["section-", "không thể hiện", TIP])


@pytest.mark.parametrize("tip", [
    "Bổ sung lời đáp hoặc chi tiết thoại thể hiện rõ cách xưng hô ba và con.",
    TIP + " Để Bình trả lời.", TIP + " Cho Bình nói câu cuối.",
    TIP + " Đổi câu cuối.", TIP + " Thêm cử chỉ sau câu hỏi.",
])
def test_no_recovery_for_a_directed_edit(monkeypatch, tip):
    with pytest.raises(ReviewEvidenceError) as error:
        run(monkeypatch, tip, observation=OBS, edit=reference)
    assert error.value.code == "unsafe_suggestion"


@pytest.mark.parametrize("observation", [
    OBS.replace("section-1", "section-0"), OBS.replace("section-1", "section-1-part-2"),
    OBS + " Xem section-0.", OBS.replace("ông Hải", "ông Nam"),
    OBS.replace("hỏi Bình", "hỏi Lan"), OBS + " Cho Bình trả lời.",
    OBS.replace("cụ thể", "“bố”"), OBS.replace("xưng hô", "dàn cảnh"),
])
def test_dont_strip_arbitrary_references(monkeypatch, observation):
    with pytest.raises(ReviewEvidenceError):
        run(monkeypatch, TIP, observation=observation, edit=reference)


@pytest.mark.parametrize("edit", [
    lambda r, c: c[1].update(draft_quote={"card_id": "section-0"}),
    lambda r, c: c[1].update(card_ids=["section-0", "section-1"]),
    lambda r, c: c[1].update(draft_quote="Mấy giờ con về?"),
    lambda r, c: c[0].update(draft_quote="Không có trong nguồn."),
    lambda r, c: c[1].update(draft_comparison="aligned"),
    lambda r, c: c[1].update(suggestion_comparison="mismatch"),
    lambda r, c: c[2].update(draft_comparison="mismatch"),
    lambda r, c: r.update(related_card_id="section-0"),
    lambda r, c: r.update(comparison="mismatch"),
])
def test_all_checks_still_bind(monkeypatch, edit):
    with pytest.raises(ReviewEvidenceError):
        run(monkeypatch, TIP, observation=OBS, edit=edit)


@pytest.mark.parametrize("line", [
    "Ông Hải hỏi Lan: “Mấy giờ con về?”", "Ông Nam hỏi Bình: “Mấy giờ con về?”",
    "Ông Hải hỏi Bình: “Con về lúc nào?”", "Ông Hải chưa hỏi Bình: “Mấy giờ con về?”",
    "Ông Hải là cha của Bình.",
])
def test_cited_card_must_support_the_exchange(monkeypatch, line):
    monkeypatch.setattr(fixture, "LINE", line)
    with pytest.raises(ReviewEvidenceError):
        run(monkeypatch, TIP, observation=OBS, edit=reference)


def test_prompt_respects_an_unanswered_question():
    prompt = card_review_guidance(english=False, trial=False, gemini=True)
    assert "không bắt buộc hai bên lên tiếng" in prompt
    assert "không đề nghị thêm lời đáp" in prompt


@pytest.mark.parametrize("tip", [
    "Làm rõ cách xưng hô.", "Bổ sung lời thoại để làm rõ cách xưng hô.",
])
def test_parent_role_and_partial_source(monkeypatch, tip):
    import test_partial_address_clarification as partial

    monkeypatch.setattr(partial, "RULE", "Cha là ông Hải. " + partial.RULE)
    monkeypatch.setattr(partial, "CUT", partial.CUT.replace("ông Hải", "ba"))
    result = run(monkeypatch, tip, observation=OBS, edit=reference)
    assert result.passed is None and not result.revision_notes[0].suggestion
    assert result.revision_notes[0].observation.endswith("?")


@pytest.mark.parametrize("rule", [
    "Bình gọi cha là “ba”, ông Nam gọi Bình là “con”.",
    "Lan gọi cha là “ba”, ông xưng “ba” và gọi Bình là “con”.",
    "Bình gọi cha là “ba”, ông gọi Nam là “con”.",
    "Bình gọi cha là “ba”, ông gọi Bình là “cháu”.",
    "Ông gọi Bình là “con”.",
    "Bình gọi cha là “ba”, ông không gọi Bình là “con”.",
])
def test_do_not_infer_a_partial_rule_from_an_unrelated_term(monkeypatch, rule):
    import test_partial_address_clarification as partial

    monkeypatch.setattr(partial, "RULE", rule)
    with pytest.raises(ReviewEvidenceError):
        run(monkeypatch, TIP, observation=OBS, edit=reference)

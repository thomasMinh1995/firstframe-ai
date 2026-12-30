"""An author decision can permit a joint action without supplying draft dialogue."""
import pytest
from test_projects import project_client  # noqa: F401
from test_scene_review_anchors import Provider, proposal  # noqa: F401

from app.application import workflow as w
from app.application.ai_provider import StructuredResult
from app.application.review_failure import ReviewEvidenceError
from app.application.scene_suggestions import OutlineCutReview, suggest_scenes

PAIR = "Hai cha con kéo thử, khóa trượt qua chỗ kẹt."
RULE = "Cảnh hai là bố giúp gỡ rồi kéo thử."
PULL = "An cùng ông Sơn kéo con trượt qua chỗ kẹt."
PREP = "Ông Sơn gỡ vải khỏi khóa."
CLAIM = "The father must pull it himself, but An and her father pull together."


class JointReview(Provider):
    def request_structured(self, request):
        self.requests.append(request.stage)
        if request.stage == "outline_cut_review":
            result = OutlineCutReview(scene=2, requirement=RULE, evidence=PULL,
                                      problem=CLAIM if len(self.requests) == 2 else "")
        else:
            result = request.response_model(scenes=[
                dict(title="Mắc", characters="An", action="An dừng tay."),
                dict(title="Gỡ", characters="An, Ông Sơn", action=PREP + " " + PULL),
            ])
        return StructuredResult(result, "test")


def test_explicit_joint_trial_does_not_regenerate_the_outline(proposal):
    context = proposal.source_outline.source.context
    context.idea = "Ông Sơn là bố của An. " + PAIR
    context.constraints = ["Đúng hai cảnh.", "Cảnh một dừng khi An dừng tay.", RULE]
    provider = JointReview("")
    result = suggest_scenes(proposal, provider)
    assert PULL in result.scenes[1].action
    assert provider.requests == ["scene_generation", "outline_cut_review"]


CHOICE = "Linh gọi mẹ là “má”, mẹ gọi Linh là “con”."
SPEECH = "Mẹ hỏi Linh: “Con về chưa?”"
OBS = "Chưa có lời xưng hô trực tiếp để kiểm tra cách gọi “má” và “con”."


def feedback(observation=OBS, speech=SPEECH, choice=CHOICE):
    ctx = dict(cards=[dict(id="c", label="Kết", text=speech)],
               decisions=[dict(id="constraint-0", text=choice, label="Giới hạn")],
               neighbor_checks=[], focus_card_ids=["c"])
    raw = w._TargetedRevisionReviewOutput(
        passed=False,
        reviews=[dict(card_id="c", related_card_id=None, decision_id="constraint-0",
                      observation=observation, comparison="uncertain", suggestion="Bổ sung một câu thoại.")],
        decision_checks=[dict(decision_id="constraint-0", card_ids=["c"], draft_quote=speech,
                              draft_comparison="uncertain", draft_reason="Chưa rõ cách xưng hô.",
                              suggestion_comparison="aligned", suggestion_reason="Phù hợp.")])
    before = raw.model_dump()
    review = w._observation_only(raw, ctx) or raw
    assert raw.model_dump() == before
    output = w.revision_evaluation(review, ctx)
    w.validate_feedback_for_publication(review.reviews[0], review.decision_checks, ctx)
    return output


def test_partial_address_evidence_only_asks_for_clarification():
    result = feedback()
    assert result.passed is None and not result.suggestions and not result.weaknesses
    note, = result.clarifications
    assert SPEECH in note and CHOICE in note and "xưng hô" in note
    assert "Chưa có" not in note and "Bổ sung" not in note


@pytest.mark.parametrize("change", [
    dict(observation=OBS + " Còn thiếu “chị”."),
    dict(speech="Linh là con của bà."),
    dict(speech="Mẹ hỏi Linh: “Về chưa?”"),
    dict(choice="Có hai nhãn “má” và “con”."),
    dict(observation="Chưa thấy chi tiết “má” và “con”."),
])
def test_unverified_quotes_still_fail_closed(change):
    with pytest.raises(ReviewEvidenceError, match="outside"):
        feedback(**change)


@pytest.mark.parametrize("idea,action,claim", [
    ("", PREP + " " + PULL, CLAIM),
    (PAIR + " Chỉ bố được kéo.", PREP + " " + PULL, CLAIM),
    (PAIR + " Chỉ ông Sơn được kéo.", PREP + " " + PULL, CLAIM),
    (PAIR, PULL + " " + PREP, CLAIM),
    (PAIR, PREP.replace("Ông Sơn", "An") + " " + PULL, CLAIM),
    (PAIR, PREP + " " + PULL.replace("An", "Hà"), CLAIM),
    (PAIR, PREP + " " + PULL.replace("kéo", "đẩy"), CLAIM),
    (PAIR, PREP + " " + PULL, "The pull happens before the required preparation."),
])
def test_joint_trial_does_not_override_other_conflicts(idea, action, claim):
    from test_staging_scene_evidence import scene

    from app.application.scene_review import review_claim

    evidence = next(line for line in action.split(". ") if "con trượt" in line)
    review = OutlineCutReview(scene=2, requirement=RULE, evidence=evidence, problem=claim)
    scenes = [scene("An dừng tay."), scene(action, "An, Ông Sơn")]
    problem, status = review_claim(review, scenes, {"2": [RULE]}, {}, [],
                                   author=["Ông Sơn là bố của An. " + idea, RULE])
    assert problem and status == "grounded"

def test_already_grounded_observation_is_preserved():
    observation = "Chưa rõ cách xưng hô qua “má” và “con”."
    result = feedback(observation=observation, speech="Linh nhìn má. Mẹ hỏi Linh “Khi nào con về?”")
    assert result.clarifications[0].endswith(observation)

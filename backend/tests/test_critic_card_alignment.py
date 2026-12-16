"""Keep each cited sentence tied to its own card and each choice to its own scope."""

import copy
import json
from types import SimpleNamespace

import pytest

from app.application.ai_provider import MalformedProviderResponseError
from app.application.prompt_loader import PromptLoader
from app.application.revision_review import review_context
from app.application.workflow import LLMEvaluationLayer
from test_critic_dialogue_evidence import DIALOGUE, NARRATION, evaluate

ADDRESS = "Bình gọi cha là ba. Ông gọi Bình là con."
HIDDEN = "Không tiết lộ ai vẽ bức tranh."


def request_for(choice, *, provider="gemini", previous=None, language="vi", answer=None):
    class StopRequest(Exception):
        pass

    captured = []

    def capture(request):
        captured.append(request)
        raise StopRequest

    model = "qwen3.5:9b-q4_K_M" if provider == "ollama" else "flash"
    engine = SimpleNamespace(metadata=SimpleNamespace(provider=provider, model=model), request_structured=capture)
    critic = LLMEvaluationLayer(engine, PromptLoader(), SimpleNamespace(load_rubric=lambda *_: {}))
    sections = [dict(title="Beginning", content="Bình nhìn cha. Bức tranh rơi. Bình cúi xuống. Cha đỡ khung.")]
    draft = dict(title="Khung gỗ", logline="Hai người đỡ bức tranh.", sections=sections)
    if previous:
        previous = dict(draft, sections=[dict(sections[0], content=previous)])
    replies = [dict(question="Cách xưng hô?", answer=answer)] if answer else []
    author = dict(idea="Một buổi chiều.", constraints=[choice], clarifications=replies)
    ctx = review_context(draft, previous, author, language == "vi", open_questions=["Ai vẽ bức tranh?"])
    snapshot = copy.deepcopy(ctx)
    with pytest.raises(StopRequest):
        critic.evaluate(SimpleNamespace(target_response_language=language, review_context=ctx),
                        SimpleNamespace(metadata=SimpleNamespace(domain_id="short-film")))
    assert ctx == snapshot
    assert len(captured) == 1
    request = captured[0]
    return request, json.loads(request.input_text.split("Card review context (JSON data):\n", 1)[1]), ctx


@pytest.mark.parametrize("language", ["vi", "en"])
def test_gemini_uses_exact_source_ids_in_reading_order(language):
    req, data, ctx = request_for(ADDRESS, language=language)
    assert data["cards"] == ctx["cards"]
    assert [c["id"] for c in data["cards"]][:2] == ["section-0", "section-0-part-1"]
    assert req.input_text.count("Bức tranh rơi.") == 1
    assert data["passages"] == [dict(section="Beginning", card_ids=[c["id"] for c in ctx["cards"][:4]])]
    assert "-part-" in req.instructions and "draft_quote" in req.instructions
    assert data["decisions"] == ctx["decisions"]
    assert data["open_questions"] == ["Ai vẽ bức tranh?"]


def test_gemini_rechecks_only_edited_card_and_its_two_neighbors():
    req, data, ctx = request_for(HIDDEN, previous="Bình nhìn cha. Bức tranh nghiêng. Bình cúi xuống. Cha đỡ khung.")
    assert data["neighbor_checks"] == ctx["neighbor_checks"]
    assert data["focus_card_ids"] == ["section-0-part-1"]
    assert data["passages"][0]["card_ids"] == [c["id"] for c in data["cards"]]
    assert "Cha đỡ khung." not in req.input_text
    assert "section-0-part-3" not in req.input_text
    assert "section-0-part-3" not in json.dumps(req.response_model.model_json_schema())


@pytest.mark.parametrize("choice", [HIDDEN, "Có thể nhấc khung nhưng không bắt buộc.", "Không ai rời phòng."])
def test_compact_review_does_not_mix_unrelated_address_rules_with_choice(choice):
    req, data, ctx = request_for(choice, provider="ollama")
    assert req.prompt_name == "card_review_compact_vi" and req.think is False
    assert data["passages"] == ctx["passages"]
    assert "xưng hô" not in req.instructions
    assert "Lời tự nhận" in req.instructions and "không bắt buộc" in req.instructions


@pytest.mark.parametrize("choice,answer", [
    (ADDRESS, None), ("Mỗi người giữ cách xưng hô đã chọn.", None), (HIDDEN, "Bình gọi ông là ba."),
])
@pytest.mark.parametrize("provider", ["ollama", "gemini"])
def test_speech_rules_apply_to_actual_address_choices(choice, answer, provider):
    req, _, _ = request_for(choice, provider=provider, answer=answer)
    assert "xưng hô" in req.instructions and "lời kể" in req.instructions.lower()


@pytest.mark.parametrize("claim", [
    "Bình dùng sai cách gọi.", "Cách gọi cha không khớp.", "Bình xưng con với cha.",
    "Bình gọi ông là bố.", "Ông gọi Bình là cháu.",
])
def test_address_objection_needs_spoken_words_even_when_paraphrased(claim):
    with pytest.raises(MalformedProviderResponseError, match="address"):
        evaluate(NARRATION, NARRATION, claim=claim)
    evaluate(DIALOGUE, "Bố", claim="Sai cách gọi.")


def test_a_choice_about_an_object_name_is_not_an_address_rule():
    evaluate("Tấm biển gọi nơi này là Bến Xưa.", "Bến Xưa", choice="Bến có tên Bến Mới.",
             claim="Cách gọi bến tàu khác lựa chọn.", tip="Sửa tên trên biển.")


def answer_check(text, choice=HIDDEN):
    from app.application.revision_review import CardReview, GroundedDecisionCheck, validate_decision_checks

    ctx = dict(cards=[dict(id="c", text=text)], decisions=[dict(id="d", text=choice)],
               neighbor_checks=[], focus_card_ids=[])
    result = CardReview(card_id="c", decision_id="d", related_card_id=None, observation="Giữ nguyên.",
                        comparison="aligned", suggestion="")
    check = GroundedDecisionCheck(decision_id="d", card_ids=["c"], draft_comparison="aligned",
                                 draft_quote=text, draft_reason="Giữ kín.", suggestion_comparison="not_applicable",
                                 suggestion_reason="Không sửa.")
    validate_decision_checks([result], [check], ctx, require_target_quote=True)


@pytest.mark.parametrize("text,choice", [
    ("Ba nói: “Tôi đã vẽ bức tranh.”", HIDDEN),
    ('Hà thưa: "Con tìm thấy thư!"', "Giữ kín ai đã tìm thấy thư."),
    ("Thảo đáp: ‘Chính tôi đã lấy chìa khóa.’", "Không cho biết ai lấy chìa khóa."),
])
def test_a_quoted_admission_cannot_be_published_as_keeping_the_answer_secret(text, choice):
    with pytest.raises(MalformedProviderResponseError, match="disclosure"):
        answer_check(text, choice)


@pytest.mark.parametrize("text", [
    "Ba hỏi: “Ai vẽ bức tranh?”", "Ba hỏi: “Tôi đã vẽ bức tranh?”", "Ba nói: “Tôi chưa vẽ bức tranh.”",
    "Ba không nói: “Tôi đã vẽ bức tranh.”", "Tấm biển ghi “Tôi đã vẽ bức tranh.”",
    "Ba nói: “Nếu tôi đã vẽ bức tranh.”", "Ba nói: “Tôi đã vẽ khung tranh.”", "Ba im lặng.",
])
def test_avoid_inferring_a_confession_from_a_question_sign_or_similar_action(text):
    answer_check(text)

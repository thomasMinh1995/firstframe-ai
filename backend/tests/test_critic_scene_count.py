"""The Critic must cite story events, not count its own retrieval units."""
from types import SimpleNamespace
import pytest
from test_critic_optional_advice import decision
from test_draft_runs import begin, complete, drafting, project_client  # noqa: F401

from app.api.routes import draft_runs
from app.application.ai_provider import ProviderMetadata
from app.application.prompt_loader import PromptLoader
from app.application.review_failure import ReviewEvidenceError
from app.application.revision_review import review_context
from app.application.workflow import LLMEvaluationLayer

LIMIT = "Đúng 2 cảnh. Cảnh đầu ở quầy vé, cảnh sau trong khán phòng."
CARD_CLAIM = "Ba phần mở đầu, giữa và kết gồm 6 card, vượt giới hạn hai cảnh."
FIX = "Thu gọn nội dung còn đúng hai cảnh."


def assess(claim, *, why="Đối chiếu câu gốc.", suggestion=FIX, split=True, choice=LIMIT, section="Ending",
           source="Bố bước vào khán phòng.", answer=None, status="mismatch", provider="gemini"):
    sections = [dict(title="Beginning", content="Mai tới quầy. Mai đưa tiền."),
                dict(title="Middle", content="Mai mua vé. Mai ngồi chờ."),
                dict(title=section, content=source)]
    if not split:
        sections = [dict(title="Beginning", content=" ".join(s["content"] for s in sections))]
    draft = dict(title="Vé", logline="Mai chờ bố.", sections=sections)
    author = dict(idea="Hai cha con đi xem phim.", constraints=[choice] if choice else [],
                  clarifications=[dict(question="Bao nhiêu cảnh?", answer=answer)] if answer else [])
    ctx = review_context(draft, None, author, True)
    card = next(c for c in ctx["cards"] if c["text"] == source)
    key = ctx["decisions"][-1]["id"]
    note = dict(card_id=card["id"], decision_id=key, related_card_id=None,
                comparison=status, observation=claim, suggestion=suggestion)
    checks = [decision(d["id"], card["id"], source, status if d["id"] == key else "aligned",
                       "aligned" if suggestion else "not_applicable") for d in ctx["decisions"]]
    checks[-1]["draft_reason"] = why

    def send(request):
        return SimpleNamespace(output=request.response_model(
            reviews=[note], passed=False, decision_checks=checks, rubric_scores=None))

    engine = SimpleNamespace(metadata=ProviderMetadata(provider, "stub"), request_structured=send)
    layer = LLMEvaluationLayer(engine, PromptLoader(), SimpleNamespace(load_rubric=lambda *_: {}))
    meta = SimpleNamespace(domain_id="short-film", artifact_id="plan")
    return layer.evaluate(SimpleNamespace(target_response_language="vi", review_context=ctx,
                                          metadata=meta), SimpleNamespace(metadata=meta))


@pytest.mark.parametrize("split", [True, False])
@pytest.mark.parametrize("claim,reason", [
    (CARD_CLAIM, "Đếm từng thẻ."),
    ("Bản thảo chia thành nhiều đoạn và card khác nhau, vượt giới hạn 2 cảnh.", "Nhìn bố cục."),
    ("Có quá nhiều cảnh.", "Mỗi thẻ được tính là một cảnh."),
    ("Số cảnh vượt yêu cầu.", "Có sáu thẻ trong ba hồi."),
])
def test_structure_cannot_prove_a_scene_violation(split, claim, reason):
    with pytest.raises(ReviewEvidenceError) as error:
        assess(claim, split=split, why=reason)
    assert error.value.code == "invalid_decision"


@pytest.mark.parametrize("opts", [dict(choice="Tối đa 2 cảnh."), dict(choice=None, answer="2"),
                                  dict(choice=None)])
def test_layout_does_not_establish_or_invent_a_limit(opts):
    with pytest.raises(ReviewEvidenceError, match="scene count"):
        assess(CARD_CLAIM, **opts)


def test_keep_cited_conflicts_and_uncertainty_instead_of_changing_the_verdict():
    extra = assess("Thẻ cuối mở cảnh thứ ba, vượt giới hạn hai cảnh.", source="Cảnh 3 ở sân ga.")
    assert extra.passed is False and extra.revision_notes[0].targets[0].quote == "Cảnh 3 ở sân ga."
    location = assess("Thẻ cuối đặt cảnh sau ở sân ga.", source="Bố bước xuống sân ga.",
                      suggestion="Đặt cảnh sau trong khán phòng.")
    assert location.passed is False
    same_place = assess("Hai cảnh cùng địa điểm, lần sau đã sang ngày mới.", status="aligned",
                        source="Hôm sau, Mai trở lại quầy.", suggestion="", choice="Đúng hai cảnh.")
    assert same_place.passed is True
    maybe = assess("Số thẻ chưa cho biết có bao nhiêu cảnh.", suggestion="Bạn muốn cắt cảnh ở đâu?",
                   status="uncertain")
    assert maybe.passed is None
    assert assess(CARD_CLAIM, provider="ollama").passed is False


@pytest.mark.parametrize("claim,source,tip", [
    ("Thẻ cuối kéo cảnh hai quá dài, vượt thời lượng.", "Bố đợi năm phút.", "Rút ngắn lúc chờ."),
    ("Trong thẻ này, địa điểm của cảnh cuối vượt ra ngoài rạp.", "Bố ra sân.", "Để bố vào rạp."),
    ("Thẻ 3 mô tả sai địa điểm của hai cảnh.", "Mai ở sân ga.", "Giữ nguyên số cảnh và sửa bối cảnh."),
    ("Thẻ kết đưa thêm một cảnh, vượt giới hạn hai cảnh.", "Cảnh thứ ba mở ra sân.", FIX),
])
def test_reference_to_card_does_not_hide_a_different_conflict(claim, source, tip):
    assert assess(claim, source=source, suggestion=tip).passed is False


@pytest.mark.parametrize("claim", [
    "Cấu trúc ba hồi tương ứng ba cảnh, quá số cảnh cho phép.",
    "Có 3 phần nên có 3 cảnh thay vì 2 cảnh.",
    "The three sections imply three scenes instead of two.",
    "Có 3 địa điểm nên vượt quá giới hạn hai cảnh.",
])
def test_a_structure_or_location_total_is_not_scene_evidence(claim):
    with pytest.raises(ReviewEvidenceError, match="scene count"):
        assess(claim)


def test_a_limit_is_not_an_annotation_and_cannot_prove_an_extra_scene():
    with pytest.raises(ReviewEvidenceError, match="scene count"):
        assess(CARD_CLAIM, source="Cảnh 2 trong rạp.")


def test_preserve_a_third_scene_proven_by_the_answer():
    assert assess("Thẻ cuối mở thêm cảnh, vượt giới hạn hai cảnh.", choice=None, answer="2",
                  source="Cảnh 3 tại sân ga.").passed is False


@pytest.mark.parametrize("claim", [
    "Đề cương có sáu thẻ ở ba phần, nhiều hơn hai cảnh.",
    "Ghi chú sản xuất nêu ba cảnh thay vì hai cảnh.",
    "Three sections mean three scenes.",
    "Có sáu đoạn nên thành sáu cảnh.",
])
def test_counting_layout_does_not_need_an_explicit_merge_instruction(claim):
    with pytest.raises(ReviewEvidenceError, match="scene count"):
        assess(claim, suggestion="Hãy giữ đúng giới hạn.")


def test_production_notes_alone_never_establish_the_number_of_narrative_scenes():
    with pytest.raises(ReviewEvidenceError, match="scene count"):
        assess("Thừa cảnh.", source="Cảnh 3 ngoài phố.", section="Production Notes")


def test_claim_about_a_card_does_not_invalidate_an_explicit_cut():
    assert assess("Thẻ cuối mở cảnh thứ ba, vượt giới hạn hai cảnh.",
                  source="Cắt sang cảnh thứ ba tại quầy vào sáng hôm sau.",
                  why="Cảnh thứ ba được chỉ rõ ngay tại điểm cắt.",
                  choice="Đúng hai cảnh.").passed is False


def test_only_relevant_story_evidence_can_substantiate_layout_claims():
    with pytest.raises(ReviewEvidenceError, match="scene count"):
        assess(CARD_CLAIM, section="Production Notes", source="Cảnh 3 là tên một dụng cụ.")
    with pytest.raises(ReviewEvidenceError, match="scene count"):
        assess(CARD_CLAIM, source="Cảnh 3 tại sân ga.", choice="Từ 2 đến 3 cảnh.")
    with pytest.raises(ReviewEvidenceError, match="scene count"):
        assess("Phần mở đầu, thân và kết vượt quá quy định 2 cảnh.", suggestion="Chỉ giữ hai cảnh.")
    with pytest.raises(ReviewEvidenceError, match="scene count"):
        assess("Each card is a scene. There are six scenes.", suggestion="Cut four scenes.")
    with pytest.raises(ReviewEvidenceError, match="scene count"):
        assess("Có ba thẻ, mỗi thẻ là một cảnh.", suggestion="Chỉ giữ hai cảnh.")
    assert assess("Thẻ cuối dẫn đến cảnh tiếp theo quá sớm.", suggestion="Dời chuyển cảnh lại.").passed is False


def test_auto_draft_preserves_the_draft_and_does_not_publish_or_resend(drafting, monkeypatch):
    provider = drafting[1][0]
    monkeypatch.setattr(provider, "metadata", ProviderMetadata("gemini", "stub"))
    client, _, project, _, url, body = begin(drafting)
    original = provider.request_structured
    calls = []

    def reply(request):
        result = original(request)
        if request.stage == "evaluation":
            calls.append(1)
            review = result.output.reviews[0]
            review.comparison, review.observation, review.suggestion = "mismatch", CARD_CLAIM, FIX
            for row in result.output.decision_checks:
                if row.decision_id == review.decision_id:
                    row.draft_comparison = "mismatch"
                row.suggestion_comparison = "aligned"
        return result

    monkeypatch.setattr(provider, "request_structured", reply)
    report, saved = complete(client, url)
    assert calls == [1] and report["review_error"] and not saved["plan_review"]
    assert saved["project"]["draft"] and saved["project"]["screenplay"]
    state = draft_runs.store().get_run(project["id"], body["request_id"])
    assert state["plan_review_failure"]["code"] == "invalid_decision"

import json

import pytest


@pytest.mark.parametrize("case", [
    "conflict", "safe", "other_card", "unchanged", "unsafe", "reveal", "optional", "denied",
    "double", "single", "ambiguous", "paired", "contradiction", "hidden_question", "early_cut", "omit",
    "still_forbidden", "removed", "invented", "blocked_by_silence", "choice_repeated",
    "keep_first", "keep_before_exit", "ambiguous_deletion", "pending_question",
])
def test_scoped_feedback_even_if_model_self_check_says_safe(case, monkeypatch):
    from app.application.ai_provider import MalformedProviderResponseError
    from app.application.dataset_corrections import validate_corrections
    from app.application.revision_review import review_context
    from app.application.workflow import create_story_generation_service
    from app.core.artifacts import PlanSection
    from app.infrastructure.ollama_provider import OllamaProvider, OllamaProviderConfig
    from test_ollama_provider import install_response

    scene, choices = "Hà đã thắp đèn.", ["Phim dừng trước khi Hà thắp đèn."]
    before, after = scene, "Hà cầm que diêm."
    if case == "conflict":
        choices.append("Phim kết thúc khi Hà đã thắp đèn.")
    if case == "reveal":
        choices = ["Không tiết lộ ai đã vẽ tranh cho tới khi hết cảnh."]
        scene = before = "Hà nói tôi đã vẽ tranh."
        after = "Hà bảo chính tôi vẽ tranh."
    if case == "optional":
        choices, scene = ["Có thể chạm vào cánh cửa nhưng không bắt buộc."], "Hà cầm que diêm."
    if case == "denied":
        choices, scene = ["Không ai rời phòng."], "Hà cầm que diêm."
    if case in {"double", "single"}:
        scene = 'Hà nói: “Tôi đã thắp đèn.”'
        mark = '"' if case == "double" else "'"
        before = scene.replace("“", mark).replace("”", mark)
    if case == "ambiguous":
        scene, before = 'Hà bảo “Vâng”, rồi lặp lại "Vâng".', "'Vâng'"
    if case == "early_cut":
        after = "Hà thắp đèn rồi đứng yên."
    if case in {"still_forbidden", "removed", "invented"}:
        choices = ["Không ai rời phòng."]
        scene = before = "Hà rời phòng."
        after = "Hà chưa rời phòng." if case == "removed" else "Hà rời phòng thật nhanh."
    if case == "blocked_by_silence":
        choices = ["Không có lời thoại."]
        scene = before = "Hà nói lớn."
        after = "Hà hỏi: “Bây giờ à?”"
    if case == "choice_repeated":
        choices = ["Không tiết lộ ai đã vẽ tranh."]
        scene = "Hà nhìn cả nhà rồi bảo tôi đã vẽ tranh."
        before, after = "nhìn cả nhà", "ho"
    if case in {"keep_first", "keep_before_exit", "ambiguous_deletion"}:
        choices = ["Không ai rời sảnh."]
        scene = before = {"keep_first": "Hà lấy vé rồi rời sảnh.",
                          "keep_before_exit": "Hà lấy vé rồi bước từ sảnh ra đường.",
                          "ambiguous_deletion": "Hà bước đi rồi lấy vé."}[case]
        after = ""
    if case == "paired":
        scene = "Hà cầm que diêm. Chiếc đèn vẫn tắt."
        choices = ["Chiếc đèn phải ở trạng thái tắt."]
    if case == "pending_question":
        choices, scene = ["Giữ kín ai đã bật đèn đến khi hết cảnh."], "Hà hỏi: “Ai bật đèn?”"
    if case == "hidden_question":
        choices = ["Không tiết lộ ai đã vẽ tranh."]
        scene = before = "Hà nói chính tôi vẽ tranh."
        after = "Hà hỏi: “Ai vẽ tranh?”"
    draft = {"title": "Chờ", "logline": "Hai người chờ.",
             "sections": [{"title": "Ending", "purpose": "", "content": scene}]}
    author = {"idea": "Hai người chờ.", "constraints": choices, "clarifications": []}
    context = review_context(draft, None, author, True)
    comparison = "aligned" if case in {"optional", "denied", "paired", "contradiction", "invented"} else "mismatch"
    assessment = dict(anchor="section-0", decision_id="constraint-0", comparison=comparison,
                      observation="Động tác cần đối chiếu.")
    if comparison == "aligned":
        assessment.update(anchor="draft-logline", decision_id="idea")
    else:
        assessment.update(suggestion=dict(before="Khác." if case == "other_card" else before,
                                          after=before if case == "unchanged" else after), edit_checks={
            "idea": dict(effect="unaffected", suggestion_reason="Không đổi tiền đề."),
            "constraint-0": dict(effect="breaks_choice" if case == "unsafe" else "preserves_choice",
                                 suggestion_reason="Giữ lựa chọn.")})
    if case == "omit":
        assessment["suggestion"].pop("after")
    data = dict(assessment=assessment, draft_checks={
        "idea": dict(draft_reason="Tiền đề.", draft_comparison="aligned", card_ids=["draft-logline"], evidence_card_id="draft-logline"),
        "constraint-0": dict(draft_reason="Cầm diêm nên đã đi và trở về." if comparison == "aligned" else "Vượt mốc.",
                             draft_comparison=comparison, card_ids=["section-0"], evidence_card_id="section-0")})
    if case == "paired":
        assessment.update(anchor="section-0/section-0-part-1", decision_id="constraint-0")
        data["draft_checks"]["constraint-0"].update(
            card_ids=["section-0", "section-0-part-1"], evidence_card_id="section-0-part-1",
            draft_reason="Đèn vẫn tắt.")
    if case == "contradiction":
        data["draft_checks"]["constraint-0"].update(draft_comparison="uncertain")
    if case == "pending_question":
        context["open_questions"] = ["Ai đã bật đèn?"]
        data["assessment"] = dict(anchor="section-0", decision_id="constraint-0",
                                  comparison="uncertain", question="Ai đã bật đèn?", observation="Đoạn này còn mở.")
        data["draft_checks"]["constraint-0"].update(draft_comparison="uncertain", evidence_card_id=None)
    calls = install_response(monkeypatch, {"done": True, "message": {"content": json.dumps(data)}})
    service = create_story_generation_service(OllamaProvider(OllamaProviderConfig(model="qwen3.5:9b-q4_K_M")))

    def review():
        return service.review(author["idea"], draft["title"], draft["logline"],
                              (PlanSection(section_id="section-0", **draft["sections"][0]),),
                              json.dumps(author), response_language="vi", review_context=context)

    if case in {"other_card", "unchanged", "unsafe", "reveal", "ambiguous", "contradiction",
                "early_cut", "still_forbidden", "invented", "blocked_by_silence", "choice_repeated", "ambiguous_deletion"}:
        with pytest.raises(MalformedProviderResponseError):
            review()
        assert calls[0][1]["json"].get("think") is False
        return
    result = review()
    if case == "pending_question":
        assert result.passed is None and result.revision_notes[0].suggestion == ""
        return
    if comparison == "mismatch":
        note, = result.revision_notes
        assert note.targets[0].quote == scene
    if case == "conflict":
        assert result.passed is None and not calls and note.suggestion.endswith("?")
        return
    sent = calls[0][1]["json"]
    assert sent["think"] is False and len(calls) == 1
    assert sent["options"]["temperature"] == 0
    if case == "paired":
        assert result.passed and "“Chiếc đèn vẫn tắt.”" in result.findings[0].message.split("↔")[0]
    elif comparison == "aligned":
        message = result.findings[0].message
        assert result.passed and not result.revision_notes and scene in message and "Cầm diêm" not in message
        assert ("cho phép" if case == "optional" else "chưa có ai rời phòng") in message
    elif case in {"keep_first", "keep_before_exit"}:
        assert result.passed is False and note.suggestion == f"Đổi “{scene}” thành “Hà lấy vé.”."
    elif case == "omit":
        assert result.passed is False and note.suggestion == f"Bỏ “{scene}”."
    else:
        assert result.passed is False and scene in note.suggestion and after in note.suggestion
    step = dict(stage="evaluation", status="completed", output={},
                request=dict(response_schema=sent["format"], input_text=sent["messages"][1]["content"]))
    corrected = validate_corrections(dict(status="completed", steps=[step]), {"0": data})["0"]
    if case == "omit":
        assert corrected["assessment"]["suggestion"]["after"] == ""
    else:
        assert corrected == data

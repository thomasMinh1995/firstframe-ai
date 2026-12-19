# Giữ rõ lý do khi FirstFrame chặn góp ý đề cương

**Fix · [#630](https://github.com/thomasMinh1995/firstframe-ai/issues/630) · PR 1 đã squash vào `dev`. PR 2 chỉ mở để duyệt.** Nền `origin/dev` ngày 19/12/2026 là [`5c4ef7f89048a959c91ff94885a02d09bfaeef48`](https://github.com/thomasMinh1995/firstframe-ai/commit/5c4ef7f89048a959c91ff94885a02d09bfaeef48). Lần thử staging dùng [`52d316a`](https://github.com/thomasMinh1995/firstframe-ai/commit/52d316a70b41a09654e6beef15ede4ef76e8d90e). Không có thay đổi liên quan trong backend và prompt giữa hai mốc.

## Mục tiêu và phạm vi

Tác giả cần biết phần góp ý nào chưa dùng được và tiếp tục làm việc trên bản đã lưu. Giảm khả năng Gemini đánh giá lẫn bản gốc và phương án sửa, đồng thời giữ nguyên điều kiện kiểm chứng trước khi hiển thị góp ý. Không đổi nội dung do tác giả quyết định, cơ chế tính phí, hạn mức, IAM, cấu hình provider, cờ triển khai hoặc hành vi gửi lại yêu cầu.

Liên quan [#356](https://github.com/thomasMinh1995/firstframe-ai/issues/356) về nguồn dẫn chứng, [#588](../bilingual-workflow/pr-36-body.md) về góp ý song ngữ và [#601](../vertex-ai/plan.md) về hai backend Gemini. #588 đã ghi nhận trường hợp tương tự. Phần còn thiếu ở đây là đối chiếu nhiều lựa chọn và giữ lý do qua từng luồng.

## Đã xác minh

- Với phim thử tiếng Việt trên staging, Vertex AI (`gemini-3.5-flash-lite`, `global`) trả HTTP 200 và `STOP` ở ba lượt đánh giá, lần lượt 696, 618, 744 token đầu ra trên trần 4.096. Hai yêu cầu góp ý riêng dừng ở [`validate_decision_checks`](https://github.com/thomasMinh1995/firstframe-ai/blob/5c4ef7f89048a959c91ff94885a02d09bfaeef48/backend/app/application/revision_review.py#L182-L201). Endpoint trực tiếp `/review` của FirstFrame trả HTTP 502. Không có dấu hiệu chạm trần token, lỗi xác thực hoặc lỗi truyền tải ở ba lượt này.
- Chỉ lần riêng cuối có đủ nhãn bên dưới. Nhận xét nhắm vào `constraint-0`, `comparison=mismatch` và có đề xuất. Mỗi dòng đến từ cùng một phản hồi của model.

| Quyết định của tác giả | `draft_comparison` | `suggestion_comparison` |
|---|---|---|
| Ý tưởng | `aligned` | `mismatch` |
| Số cảnh và bối cảnh | `mismatch` | `aligned` |
| Nhân vật và lời thoại | `aligned` | `mismatch` |
| Thời lượng | `aligned` | `mismatch` |

Với đề xuất có nội dung đi qua hàm này, **chỉ một** dòng `mismatch` hoặc `uncertain` ở cột sau sửa đã đủ phát sinh `unsafe_suggestion`. Mã còn được dùng cho các vi phạm khác, nên giao diện không được khẳng định model đã làm sai một lựa chọn cụ thể. Không có nguyên văn để phân biệt xung đột thật với việc tự đánh giá sai. Không suy ngược mã của lượt tự động từ hai lần góp ý riêng.

| Luồng | Hiện trạng | Kết quả cần có |
|---|---|---|
| Góp ý riêng | [`/review`](https://github.com/thomasMinh1995/firstframe-ai/blob/5c4ef7f89048a959c91ff94885a02d09bfaeef48/backend/app/api/error_codes.py#L37-L48) trả 502 kèm mã chi tiết. [Workspace](https://github.com/thomasMinh1995/firstframe-ai/blob/5c4ef7f89048a959c91ff94885a02d09bfaeef48/frontend/app/Workspace.tsx#L475-L492) gọi [`/review/stream`](https://github.com/thomasMinh1995/firstframe-ai/blob/5c4ef7f89048a959c91ff94885a02d09bfaeef48/frontend/app/projectsApi.ts#L90-L104), nhận HTTP 200 với sự kiện NDJSON cuối `type=error` và `code=unsafe_suggestion`. [`apiProblem`](https://github.com/thomasMinh1995/firstframe-ai/blob/5c4ef7f89048a959c91ff94885a02d09bfaeef48/frontend/app/uiProblems.ts#L73-L90) chuyển 502 thành `invalid_provider_response`, còn [`apiProblem(0, event)`](https://github.com/thomasMinh1995/firstframe-ai/blob/5c4ef7f89048a959c91ff94885a02d09bfaeef48/frontend/app/projectsApi.ts#L137-L142) chuyển lỗi sự kiện thành `request_failed`. | Giữ mã ở cả hai đường, không đổi giao thức HTTP hoặc streaming. Hiện lý do đúng ngôn ngữ. |
| `/plan/stream?checkpoints=true` | [Checkpoint](https://github.com/thomasMinh1995/firstframe-ai/blob/5c4ef7f89048a959c91ff94885a02d09bfaeef48/backend/app/api/routes/projects.py#L815-L825) đã có `critic_status=failed` và `critic_error_code`. Lịch sử hiện thông báo chung. | Hiện lý do tại đúng phiên bản thất bại khi có mã. |
| Tạo nháp | [`_review_failure`](https://github.com/thomasMinh1995/firstframe-ai/blob/5c4ef7f89048a959c91ff94885a02d09bfaeef48/backend/app/application/draft_workflow.py#L155-L161) và [`brief`](https://github.com/thomasMinh1995/firstframe-ai/blob/5c4ef7f89048a959c91ff94885a02d09bfaeef48/backend/app/api/routes/draft_runs.py#L73-L82) cho `review_unavailable` và `incomplete`. Lượt thử vẫn `ready`, có hai cảnh và PDF. | `plan_review` giữ `warning` và mã cụ thể nếu có. Không quy lỗi cho cả phim hoặc một cảnh. |

## Cách tái hiện không dùng dịch vụ

Trong checkout cách ly có dependency backend, chạy từ `backend/` bằng `PYTHON_DOTENV_DISABLED=1 python -` và đưa đoạn dưới vào đầu vào chuẩn. Dữ liệu hư cấu chỉ mô phỏng nhãn, không dùng tác phẩm hoặc lời gợi ý từ staging. Đã kiểm đầu ra `3/3` trên SHA nền. Đây là kiểm tra một hàm, không đánh giá ý nghĩa câu văn hay toàn bộ quy trình.

```python
from app.application.review_failure import ReviewEvidenceError
from app.application.revision_review import (
    CardReview, GroundedDecisionCheck, validate_decision_checks,
)

quote = "Mai trả vé ở sân ga."
decisions = [
    ("idea", "Mai trả vé."), ("constraint-0", "Tại quầy vé."),
    ("constraint-1", "Chỉ có Mai, không thoại."), ("constraint-2", "Dưới một phút."),
]
context = {
    "decisions": [{"id": k, "text": v} for k, v in decisions],
    "cards": [{"id": "a", "text": quote}], "focus_card_ids": ["a"], "neighbor_checks": [],
}
review = CardReview(card_id="a", related_card_id=None, decision_id="constraint-0",
    comparison="mismatch", observation="Khác địa điểm.", suggestion="Đổi sân ga thành quầy vé.")

def inspect_labels(after):
    checks = [GroundedDecisionCheck(
        decision_id=k, card_ids=["a"], draft_quote=quote, draft_reason="Kiểm bản gốc.",
        draft_comparison="mismatch" if k == "constraint-0" else "aligned",
        suggestion_comparison=mark, suggestion_reason="Kiểm bản sửa.",
    ) for (k, _), mark in zip(decisions, after, strict=True)]
    try:
        validate_decision_checks([review], checks, context, require_target_quote=True)
    except ReviewEvidenceError as exc:
        return exc.code
    return "ok"

assert inspect_labels(["mismatch", "aligned", "mismatch", "mismatch"]) == "unsafe_suggestion"
assert inspect_labels(["aligned", "aligned", "uncertain", "aligned"]) == "unsafe_suggestion"
assert inspect_labels(["aligned"] * 4) == "ok"
print("3/3")
```

Đã chạy đạt 288 ca có sẵn bằng lệnh sau tại `backend/`. Có 30 ca chẩn đoán tạm, gồm 16 ca kiểm API trực tiếp, tạo nháp và checkpoint, cùng 14 ca cho `/review/stream`. Trong các ca góp ý riêng, hai nhánh `vertex` và `developer` nhận cùng gói giả lập trả 200/`STOP`, mỗi yêu cầu góp ý riêng gửi đúng một lần. Cả hai trạng thái cờ song ngữ đều tái hiện lỗi với cùng nhãn. Chỉ thay câu gợi ý vẫn bị chặn, đổi nhãn sau sửa sang phù hợp ở ca đối chứng thì API trả 200. Thử riêng hai luồng tự động với provider giả cho thấy việc giữ hoặc mất mã như bảng. Các ca tạm cần chuyển thành test bền vững của repo khi triển khai.

```sh
PYTHON_DOTENV_DISABLED=1 python -m pytest -q \
  tests/test_decision_checks.py tests/test_critic_optional_advice.py \
  tests/test_completed_critic_failures.py tests/test_bilingual_plan_feedback.py \
  tests/test_story_plan_review_contract.py tests/test_critic_card_alignment.py \
  tests/test_plan_recovery.py tests/test_draft_runs.py \
  tests/test_gemini_backend.py tests/test_vertex_transport.py
```

## Thứ tự thực hiện

| Phần | Nhánh dự kiến → base | Phụ thuộc | Dự toán cả test và tài liệu |
|---|---|---|---|
| [PR 1](pr-1-body.md) · #630 | `fix/plan-review-unsafe-diagnostics` → `dev` | Nền mới nhất đã xác minh | +410 / −45 = 455 dòng |
| [PR 2](pr-2-body.md) · #630 | `fix/gemini-plan-review-constraints` → `dev` | Sau khi PR 1 squash vào `dev` | +265 / −55 = 320 dòng |

Mỗi PR tối đa 499 dòng thêm và xóa, gồm cả file sinh và lockfile. Nếu vượt, tách phần độc lập và cập nhật kế hoạch trước khi mở. Chỉ squash PR 1 khi kiểm tra đạt. Để PR 2 cho chủ dự án duyệt.

### PR 1 · Trả đúng thông báo và giữ trạng thái bản đã lưu

1. Dựng fixture mới trong `tests/test_plan_review_constraints.py`. Gửi cùng dữ liệu giả qua hai backend. Kiểm lỗi ở một quyết định ngoài thẻ đang sửa, trường hợp `uncertain`, ca hợp lệ và nguồn sai. Kiểm số lần gọi, bản ghi trước và sau, mã 502 ở `/review`, sự kiện lỗi cuối trên HTTP 200 ở `/review/stream`, lỗi ngôn ngữ, 429, 503 và kết quả chưa xác định bằng từng ca độc lập.
2. Ở `failed_plan_review` trong [draft_workflow.py](../../../backend/app/application/draft_workflow.py), lấy mã qua [`critic_error_code`](../../../backend/app/application/review_failure.py) và cho phép `unsafe_suggestion` trên `WorkflowItem.error_code` của `plan_review` trong [schema](../../../backend/app/api/schemas/draft_runs.py). Tôn trọng hủy trước khi phân loại. Giữ `review_error_code` chung tương thích cho bản cũ, không phân loại theo chuỗi exception. Không đổi nhánh góp ý cảnh dùng chung hàm. Tránh lưu thêm câu chữ bị từ chối.
3. Dùng mã của mục tương ứng trong [runMessages.ts](../../../frontend/app/runMessages.ts) và [DraftRunPanel.tsx](../../../frontend/app/DraftRunPanel.tsx). Nếu sau đó một cảnh cũng lỗi, hiện riêng từng nguyên nhân, tránh hiện hai thông báo cho cùng một lỗi. Giữ mã đã có của [projectsApi.ts](../../../frontend/app/projectsApi.ts) khi đọc checkpoint. Ánh xạ trong [uiProblems.ts](../../../frontend/app/uiProblems.ts) và [Workspace.tsx](../../../frontend/app/Workspace.tsx) theo đúng bản đang xem. Không gán mã mới cho bản cũ thiếu dữ liệu.
4. Dùng nội dung thật ở Workspace, dòng “Chưa có góp ý hợp lệ”, fixture [ui_workspace_fixture.py](../../../backend/tests/ui_workspace_fixture.py), [DESIGN.md](../../../DESIGN.md) và kiểu `form-message` trong [globals.css](../../../frontend/app/globals.css). Dùng thông báo tại chỗ để tác giả tiếp tục viết. Giữ bố cục, màu, vùng thông báo và thứ tự focus hiện có.

| Trạng thái | Hành vi |
|---|---|
| Chưa có góp ý hoặc đang chờ | Giữ thao tác hiện có. Xóa lỗi cũ khi bắt đầu lượt mới, ngăn gửi hai lần. |
| Bị chặn | VI “FirstFrame chưa xác nhận được đề xuất có phù hợp với mọi lựa chọn của bạn hay không. Đề cương đã lưu vẫn giữ nguyên.” EN “FirstFrame couldn’t verify that the suggestion fits all your choices. Your saved outline is unchanged.” |
| Hợp lệ hoặc đang xem bản cũ | Giữ góp ý đúng nguồn và nhãn phiên bản. Tác giả vẫn đọc, sửa, chọn bản và xuất PDF. Khi thành công, bỏ cảnh báo đúng lượt. |
| Mã lạ, lỗi khác hoặc thiếu mã | Giữ cách xử lý hiện có. Không hiển thị dữ liệu nhạy cảm, đề xuất bị chặn, exception hoặc thông báo nhầm lỗi mạng. |

**RED dự kiến** — Thêm ca yêu cầu mã ở mục `plan_review` và thông báo cụ thể ở ba luồng Việt/Anh. Hiện mất mã ở tạo nháp và thông báo chung ở UI. Cả `apiProblem(502, body)` và `apiProblem(0, event)` cần giữ mã. Test backend giữ mã API riêng, sự kiện và checkpoint phải xanh từ đầu. **GREEN** — Cả ba luồng phân biệt được nguyên nhân hợp lệ, không sửa dữ liệu cũ, tải lại không gọi model. Kiểm với lệnh dưới và `cd frontend && pnpm test` từ gốc repo, bao gồm `draft-workflow.cjs`, `ui-language.cjs` và `writing-target.cjs`.

```sh
cd backend
PYTHON_DOTENV_DISABLED=1 python -m pytest -q tests/test_plan_review_constraints.py \
  tests/test_draft_runs.py tests/test_plan_recovery.py tests/test_completed_critic_failures.py
```

### PR 2 · Tách bản gốc và kết quả sau sửa khi góp ý

- [Prompt VI](../../../domains/short-film/prompts/card_review_vi_prompt.md) đã yêu cầu trung thực. [workflow.py](https://github.com/thomasMinh1995/firstframe-ai/blob/5c4ef7f89048a959c91ff94885a02d09bfaeef48/backend/app/application/workflow.py#L479-L521) thêm hướng dẫn chi tiết trước/sau khi [cờ song ngữ](../../../backend/app/application/generated_language.py) bật. Chưa xác minh cờ tại thời điểm xảy ra lỗi. Không mặc định thiếu chỉ dẫn là nguyên nhân duy nhất.
- Tách phần hướng dẫn đối chiếu chung, đưa đúng một lần vào yêu cầu đánh giá có thẻ của Gemini khi bật hoặc tắt cờ, cho cả VI và [EN](../../../domains/short-film/prompts/card_review_prompt.md). Giữ chỉ dẫn ngôn ngữ khác, nhánh Ollama, quy tắc kiểm trích dẫn, số lần gọi, schema và ngân sách hiện có.
- Đối chiếu bản gốc trước. Đề xuất sửa tối thiểu, hình dung toàn bộ kết quả khi chỉ áp dụng sửa đó, kiểm từng lựa chọn riêng. Ví dụ, sửa địa điểm có thể giữ nguyên nhân vật và lời thoại. Chỉ đánh giá phù hợp khi có căn cứ. Báo thật xung đột hoặc thiếu căn cứ. Không biến nhãn lỗi thành `aligned`, ép `not_applicable`, xóa đề xuất khi `comparison=mismatch` hay mở rộng `_observation_only` để lách kiểm tra.
- Kiểm hash prompt của `configuration` và yêu cầu lưu bởi `RecordedProvider`. Thử mở lại checkpoint cũ sau đổi chỉ dẫn, kể cả thay đổi trong mã Python. Tôn trọng chặn khi cấu hình khác hoặc kết quả chưa rõ. Không tự sinh lại và không bỏ bản cũ.

**RED dự kiến** — Trong `tests/test_plan_review_constraints.py`, bắt nội dung yêu cầu qua transport giả. Khi cờ tắt, yêu cầu thiếu chỉ dẫn tách hai lần đối chiếu. Kiểm cả hai ngôn ngữ, hai backend, bật và tắt cờ, hướng dẫn không lặp. **GREEN** — Hướng dẫn đầy đủ, không đổi các nhánh ngoài phạm vi. Thử nguồn sai, phương án ép thoại, kéo dài sau điểm cắt, xung đột thật và đối chứng sửa hợp lệ ở mức API. Giữ chặn ngay cả khi model tự gắn nhãn phù hợp trái quy tắc kiểm chứng hiện có.

```sh
cd backend
PYTHON_DOTENV_DISABLED=1 python -m pytest -q tests/test_plan_review_constraints.py \
  tests/test_bilingual_plan_feedback.py tests/test_decision_checks.py \
  tests/test_critic_card_alignment.py tests/test_critic_optional_advice.py \
  tests/test_story_plan_review_contract.py tests/test_gemini_backend.py tests/test_vertex_transport.py
```

## Nhật ký triển khai

- [PR 1 #633](https://github.com/thomasMinh1995/firstframe-ai/pull/633) · Đã tự review toàn bộ 14 tệp của `e31c4523574cabdba55a7147339b452003d93ad0`, +429 / −7. CI 4/4 đạt, squash vào `dev` tại [`2c62fda6a3f03994dd077d2302e24a9e12f96412`](https://github.com/thomasMinh1995/firstframe-ai/commit/2c62fda6a3f03994dd077d2302e24a9e12f96412).
- PR 1 · Nền `5c4ef7f89048a959c91ff94885a02d09bfaeef48`. RED ở cả hai biến thể `test_unsafe_plan_warning_survives_scene_reviews` với `review_unavailable`. 16 ca đối chứng API đã xanh. Sáu ca trong `frontend/tests/unsafe-suggestion.cjs` trượt vì thông báo mất lý do ở cả hai ngôn ngữ.
- GREEN · `test_plan_review_constraints.py` đạt 19/19, chạy chung 288 ca nền đạt 307/307. Sáu ca giao diện đạt. Đã kiểm thêm hủy thao tác, lỗi của cảnh và thông điệp trùng tên mã. Mã chi tiết thuộc về mục `plan_review`, mã tổng hợp vẫn tương thích. Dùng tên Firstframe và khung truyện theo cách gọi trên giao diện. Chạy thêm 255 ca về tiến độ, khôi phục nháp, chọn bản, PDF, lời thoại, trích dẫn và điểm cắt. Kết quả đều đạt.
- Môi trường · Python 3.13, Node 26, `npm ci --offline` theo lockfile. SQLite tạm, tắt dotenv, chặn kết nối ra ngoài ở backend và chỉ dùng nhà cung cấp giả. Không thay đổi billing.
- Frontend · Đạt typecheck, lint, 47 bộ test, build và kiểm diff. Chrome 320/390/1440 × 900 px kiểm `first-story-plan-adoption.browser.cjs` với luồng thành công và bị chặn. Mở lại lịch sử, chọn bản bằng Enter, góp ý riêng không làm mất nội dung. Kiểm QA bổ sung trong tạo nháp với Tab, Space, focus, đổi ngôn ngữ, đọc bản đã lưu và lỗi đồng thời ở cảnh 1. Tương phản chữ cảnh báo 6,80:1, không tràn ngang. Đạt 56/56 ca `pnpm test:browser:screenplay-mobile`.

- PR 2 · Nền `2c62fda6a3f03994dd077d2302e24a9e12f96412`. RED với `python -m pytest -q tests/test_plan_review_constraints.py` tại `backend/`. Trước khi sửa có 9 ca trượt, 25 đạt. Bốn ca tắt cờ thiếu cách đối chiếu trước/sau, bốn ca bật cờ thiếu chỉ dẫn phân biệt phần thay đổi và phần giữ nguyên. Một ca cho phép tiếp tục dù chưa xác định được phiên bản chỉ dẫn Gemini.
- GREEN · 44/44 ca mục tiêu và 332/332 ca cùng nhóm hồi quy. Đã kiểm xung đột đơn lẻ, nhãn chưa chắc, nguồn sai, sửa hợp lệ, ép thoại, vượt điểm cắt, chuyển trạng thái và số lần gọi. Đạt typecheck, lint, 47 bộ test frontend, build và kiểm diff. Chạy toàn bộ backend với `python -m pytest -q` được 4.649 ca đạt. Một ca bỏ qua ở `test_harness_reference_experiment.py` do hợp đồng cũ và 7 cảnh báo Pydantic ở `test_short_film_ending.py` đều giống bản nền khi kiểm lại hai tệp.
- Đối chiếu tám cặp yêu cầu qua hai transport giả, hai ngôn ngữ và hai trạng thái cờ. Chỉ phần `systemInstruction` đổi. Khi bật/tắt cờ, tiếng Việt tăng 344/736 ký tự, tiếng Anh tăng 367/797 ký tự. Đo ký tự giúp rà mức tăng văn bản, chưa xác định token tính phí hoặc hiệu quả thực tế. Chỉ dẫn cho các provider khác khớp từng ký tự với `2c62fda`.
- Lượt cũ do Gemini góp ý đề cương thiếu mã nhận diện hướng dẫn hoặc có mã khác sẽ gặp `configuration_changed` khi tiếp tục. Tác giả còn đọc được bản đã lưu. Hệ thống không tự gửi lại. Các provider khác giữ cấu hình trước đó.

## Nghiệm thu và giới hạn

- [x] Mỗi PR ghi SHA nền mới, bằng chứng RED và GREEN, số dòng thật, kiểm lại nhóm 288 ca và các ca bổ sung. Test cách ly không chứa `.env*`, tắt tự nạp dotenv, xác minh SQLite tạm riêng và chặn mạng tới AI. Dùng fixture, không dùng credential thật.
- [x] Trước mỗi PR chạy `cd frontend && pnpm typecheck && pnpm lint && pnpm test && pnpm build && git diff --check` từ gốc checkout cách ly. Với PR 1, kiểm trình duyệt desktop, 320 px, 390 px, Tab, focus, Enter, thông báo khi đổi bản và tải lại. Xác nhận đọc, sửa, chọn bản và xuất PDF vẫn được.
- [x] Không tự thử lại, gửi thêm thông tin ra ngoài, in prompt hoặc đầu ra thô. Không nâng cấp billing. Nếu thay đổi prompt gây hồi quy, hoàn tác riêng PR 2 và giữ chẩn đoán của PR 1. Kiểm tương thích dữ liệu đã lưu trước khi hoàn tác PR 1.

**Đánh giá tùy chọn sau triển khai.** Đánh giá chất lượng sinh mới là bước riêng cần duyệt trước, có trần chi phí và số lượt cố định. Ghép cặp cùng đề cương hư cấu, model, vùng và cài đặt giữa hai phiên bản. Ghi phiên bản prompt, số ca được chấp nhận đúng, bị chặn đúng, bị chặn nhầm và lọt xung đột theo đối chiếu thủ công. Không kết luận chất lượng tăng chỉ từ tỷ lệ 502 giảm hoặc kết quả giả lập.

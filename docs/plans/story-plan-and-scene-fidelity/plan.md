# Kế hoạch xử lý ba lỗi P0 cho góp ý đề cương và hành động trong kịch bản

**Trạng thái** · Đã triển khai sáu phần trong mã nguồn từ [nền `941dd63`](https://github.com/thomasMinh1995/firstframe-ai/commit/941dd6397287283cbe9f87c42043568760fbc878). Xem nhật ký ở cuối tài liệu và [PR cuối cùng](https://github.com/thomasMinh1995/firstframe-ai/pulls?q=is%3Apr+head%3Afix%2Frestore-validated-plan-reviews) để đối chiếu CI và bản squash. #647 đã đóng. #297 và #648 còn các điều kiện nghiệm thu được ghi riêng.

## Kết quả tác giả cần nhận

| Task | Vấn đề cần sửa | Điều kiện nghiệm thu |
|---|---|---|
| 1 · [#647](https://github.com/thomasMinh1995/firstframe-ai/issues/647) | Critic dùng số phần và thẻ để suy ra số cảnh. | Cùng diễn biến chia thành nhiều thẻ vẫn nhận cùng kết luận. Vi phạm thật có căn cứ và trỏ đúng đoạn. |
| 2 · [#297](https://github.com/thomasMinh1995/firstframe-ai/issues/297) | Bố bấm vé quá sớm. | Mai đợi trong khán phòng, bố bước vào, bấm cả hai vé rồi ngồi xuống khi màn ảnh sáng lên. Dàn cảnh, Writer và PDF giữ cùng thứ tự. |
| 3 · [#648](https://github.com/thomasMinh1995/firstframe-ai/issues/648) | Flash MINIMAL trả kết quả nhưng bước góp ý cảnh báo và không có bản lưu. | Tách nguyên nhân theo bước, sửa đường lỗi có bằng chứng, lưu và đọc lại góp ý hợp lệ đúng phiên bản. Giữ chặn kết quả không hợp lệ. |

[Đối chiếu ba lượt và ví dụ chạy lại không cần AI](doi-chieu.md). Phân biệt ba kết quả độc lập là bước xử lý hoàn tất, nhận xét có căn cứ và kịch bản bám đề bài. `passed=false` có thể là một góp ý hợp lệ. PDF xuất thành công chưa đủ để xác nhận ba tiêu chí.

## Thứ tự triển khai và giới hạn dòng

Ưu tiên PR 1 để thấy nguyên nhân trước khi thay chỉ dẫn Critic. Sau đó xử lý #647 và #297. Nếu xác định được lỗi #648 sớm, đưa PR 6 lên sau PR 1 và kiểm lại PR 2 trên nền mới. Nếu chưa có bằng chứng, tiếp tục các phần độc lập và giữ #648 mở.

| PR | Issue | Nhánh fix và base | Thêm / xóa | Phụ thuộc |
|---|---|---|---|---|
| [1](pr-1-body.md) | #648 | `fix/plan-review-failure-causes` → `dev` | +439 / −28 = 467 | Đo trước khi sửa |
| [2](pr-2-body.md) | #647 | `fix/ground-story-plan-scene-count` → `dev` | +355 / −37 = 392 | Sau PR 1 để so nguyên nhân |
| [3](pr-3-body.md) | #297 | `fix/preserve-author-action-sequence` → `dev` | +362 / −36 = 398 | Độc lập với PR 2 |
| [4](pr-4-body.md) | #297 | `fix/check-action-sequence-before-writing` → `dev` | +342 / −40 = 382 | Sau PR 3 |
| [5](pr-5-body.md) | #297 | `fix/verify-screenplay-action-sequence` → `dev` | +360 / −44 = 404 | Sau PR 4 |
| [6](pr-6-body.md) | #648 | `fix/restore-validated-plan-reviews` → `dev` | +256 / −32 = 288 | Sau PR 1, khi tái hiện được |

Dự toán tính cả kiểm thử, tài liệu và tệp sinh. Dự toán PR 1 gồm cả kế hoạch, bằng chứng và sáu mẫu thân PR để các liên kết cùng hoạt động. Tối đa **499 dòng thêm cộng xóa mỗi PR**. Nếu dự toán thay đổi, tách phần độc lập và thêm mẫu trước khi mở PR. Chỉ đóng #647 khi đủ đối chứng. PR 3–5 dùng `Refs #297` vì còn nghiệm thu hai phim gia đình và thời lượng. PR 1 chỉ tham chiếu #648.

## PR 1 · Chẩn đoán góp ý bị thiếu

- Đi theo [GeminiProvider](../../../backend/app/infrastructure/gemini_provider.py) → [LLMEvaluationLayer](../../../backend/app/application/workflow.py) → [kiểm chứng](../../../backend/app/application/revision_review.py) → [lưu kết quả](../../../backend/app/application/draft_workflow.py) → [đọc trạng thái](../../../backend/app/api/routes/draft_runs.py) và đọc lại ứng viên. Đặt phản hồi giả riêng ở từng ranh giới, kể cả lỗi lưu sau khi đã đánh giá xong.
- Dùng [`critic_error_code`](../../../backend/app/application/review_failure.py) và danh sách mã giai đoạn cố định. Gắn nguyên nhân cho đúng `plan_review` của lượt và phiên bản. Giữ tương thích `WorkflowItem.error_code`, `review_error_code` và các bản cũ. Ưu tiên trường chẩn đoán nội bộ riêng có thể kiểm trong bài test, không thêm trường tự do vào API.
- Không lưu thêm `str(error)`, prompt, trích dẫn, phản hồi hoặc dữ liệu người dùng. Kiểm lỗi chưa biết, hủy, sai ngôn ngữ, `unsafe_suggestion`, 429, 503, `unknown_result` và lỗi rà soát cảnh đến sau. Giữ cách tính lượt gọi, quy tắc tiếp tục và bảo vệ bản nháp của [#630](../vertex-plan-review/plan.md).
- **Đỏ** trên lỗi giả có mã khác nhau nhưng cùng mất nguyên nhân sau ghi và đọc lại. **Xanh** khi phân biệt được từng mã và giai đoạn, lý do cũ không bị ghi đè, không rò nội dung và không tự gửi lại.

## PR 2 · Đếm cảnh bằng bằng chứng trong đề cương

- Giữ nguyên văn giới hạn nguồn và phân biệt đúng, tối đa, tối thiểu, khoảng và chưa chốt qua [`scene_count_bounds`](../../../backend/app/application/scene_count.py). Tách giới hạn của tác giả khỏi số cảnh có thể kiểm chứng trong đề cương. Kiểm `review_context`, `review_card_ids` và `_evaluation_input` để biết đúng phần Critic được xem, nhất là khi chỉ sửa một thẻ.
- Bổ sung vào `card_review_guidance` cho Gemini VI/EN. Thẻ là đơn vị trích dẫn. Ba hồi, số đoạn, số bối cảnh hoặc riêng ghi chú sản xuất đều không đủ để kết luận. Xét tiêu đề cảnh, mốc thời gian, chuyển cảnh và diễn biến có nguồn. Không dùng dàn cảnh hoặc PDF sinh sau để chấm ngược.
- Sau kiểm ID và trích dẫn, kiểm căn cứ của nhận xét về **số cảnh** trước khi xuất bản. Từ chối kết luận chỉ dựa vào số thẻ. Không đổi nhãn sai thành `aligned`, không xóa tùy tiện đề xuất và không suy ra cả phim đạt. Với dữ liệu thiếu, chấp nhận yêu cầu làm rõ có nguồn theo hợp đồng hiện hành. Giữ lỗi thật về địa điểm trong cùng ràng buộc. Nếu cần bổ sung trường bằng chứng, đánh giá tương thích schema và checkpoint trước.
- **Đỏ** khi phát lại hai biến thể nhận xét sai và khi tách thẻ làm đổi kết luận. **Xanh** với hai cảnh đúng, hai cảnh cùng địa điểm khác thời điểm, cảnh thứ ba có thật, góp ý chỉ thấy một đoạn, không giới hạn và lấy giới hạn từ câu làm rõ. Giữ nguyên các ca chặn `unsafe_suggestion`. Chạy cả hai backend Gemini, hai ngôn ngữ và hai trạng thái cờ song ngữ. Kiểm `gemini_plan_review` khi hướng dẫn đổi.

## PR 3 · Chuyển đúng hành động từ nguồn tác giả

- Mở rộng [`scene_requirements`](../../../backend/app/application/outline_cuts.py) cho văn xuôi khi tác giả gắn rõ hai cảnh với “đầu” và “sau” hoặc “cuối”. Ghép theo địa điểm và trình tự được nói rõ. Dùng phiên bản `AuthorContext` đã chọn, gồm ý tưởng, giới hạn và câu trả lời. Lưu dấu nguồn và thứ tự trong cấu trúc tạm của yêu cầu. Tái dùng cơ chế chỉ dẫn đánh số.
- Mỗi mốc có đoạn nguồn, cảnh đích, chủ thể, hành động, đối tượng và quan hệ trước/sau khi xác định được. Phân biệt hành động xảy ra với nhắc lại, phủ định hoặc mong muốn. Thiếu căn cứ thì giữ câu gốc để hỏi lại. Nếu tác giả đổi lựa chọn, tính lại từ phiên bản mới. Không suy mốc từ lời AI.
- Chuyển yêu cầu cho Planner và [dàn cảnh](../../../backend/app/application/scene_suggestions.py) qua dữ liệu đã có như `author_scene_requirements`. Kiểm [`story_sections`](../../../backend/app/application/story_turns.py) và đầu ra đề cương. Lỗi rõ phải được báo tại bước đang xử lý. Bản do người dùng lưu vẫn đọc và sửa được, mốc gốc tiếp tục có hiệu lực khi đề cương thiếu chi tiết.
- **Đỏ** vì đúng hai cảnh nhưng chỉ dẫn theo cảnh rỗng, hoặc theo đề cương sai. **Xanh** khi cảnh một chỉ có yêu cầu ở quầy, cảnh hai nhận đúng chuỗi vào rạp → bấm vé → ngồi, cả khi tiêu đề không đánh số. Giữ ca đánh số, câu trả lời làm rõ, lời thoại khóa, nguồn mơ hồ và câu chuyện mở hộp.

## PR 4 · Từ chối dàn cảnh sai mốc trước Writer

- Kiểm trên dữ liệu gốc và bản sau xử lý tại `suggest_scenes` và `outline_cut_problem`. Dùng cùng đối chiếu cho tạo danh sách, sửa một cảnh, [mở Writer trực tiếp](../../../backend/app/api/routes/screenplays.py) và tiếp tục từ `draft_workflow`. Đọc cả hành động lẫn chuyển cảnh. Không gộp một lần nhắc lại với một lần thực hiện mới.
- Đối chiếu chủ thể, đối tượng và thứ tự trong đúng cảnh. Chấp nhận cách diễn đạt tương đương có căn cứ. Trao vé ở quầy vẫn hợp lệ. Từ chối bấm ở quầy, sai người, lặp, bỏ hẳn hoặc ngồi trước khi bấm. Có ca hai cảnh cùng địa điểm và ca người dùng thực sự cho phép làm ở quầy. Tránh so chuỗi toàn câu hoặc viết riêng điều kiện cho vé.
- **Đỏ** khi bản vi phạm được chuyển cho Writer. **Xanh** khi luồng thủ công báo đúng cảnh, luồng tự động và tiếp tục dừng trước lần gọi Writer, giữ checkpoint sửa được. Kiểm số lần gửi theo đường hiện hành, không mở thêm vòng tự sửa. Bảo toàn [bàn giao #328](../preserve-scene-cut-constraints-from-brief/plan.md) và [kiểm điểm dừng #329](../validate-outline-cuts-before-writer/plan.md).

## PR 5 · Duy trì mốc trong kịch bản được chọn

- Khi dàn cảnh đã đúng, truyền phần mốc của cảnh đích vào [`write_scene`](../../../backend/app/application/screenplay_writing.py) theo ngân sách ngữ cảnh sẵn có. Kiểm `_check_written`, [`validate_continuity`](../../../backend/app/application/bilingual_continuity.py) và `validate_preview`. Với thao tác sửa vài khối, đối chiếu trên bản ghép trong phạm vi cảnh, không bắt mỗi khối lặp toàn bộ hành động.
- **Đỏ** khi Writer bỏ hoặc dời hành động sau khi dàn cảnh đạt. **Xanh** khi từ chối bản AI sai, giữ nguyên bản tác giả, đọc lại được bản đúng và xuất PDF từ chính bản đã chọn. Kiểm thứ tự theo tiêu đề cảnh và khối, bỏ khác biệt xuống dòng do PDF. Không viết lại khi xuất hoặc biến thao tác lưu tay thành lượt gọi AI.
- Chạy lại ca đoạn kết, thoại, điểm cắt, thời lượng và hai phim gia đình theo [kế hoạch cũ](../short-film-ending-beats/plan.md). Phân biệt kết quả giả, phát lại và diễn thử. Để mở #297 cho đến khi có đủ bằng chứng cũ, kể cả yêu cầu PDF kèm ảnh và thời lượng.

## PR 6 · Khắc phục đúng đường lỗi của #648

- **Điều kiện mở PR** là có ca thất bại lặp lại được sau PR 1 và đối chứng chỉ khác một yếu tố. Tách yêu cầu có cùng đầu vào trước/sau PR 2. Kiểm lần lượt đọc phản hồi, kiểm schema, ID và trích dẫn, đối chiếu đề xuất, tạo `EvaluationArtifact`, ghi `plan_review_result`, đọc lại ứng viên và bản được chọn.
- Nếu dữ liệu đúng nhưng bị từ chối, sửa phần chuyển đổi hoặc đối chiếu đã xác định. Nếu nguồn thực sự sai, giữ chặn và sửa chỉ dẫn tạo chứng cứ ở đầu vào. Nếu đã có artifact nhưng mất khi lưu, sửa liên kết phiên bản hoặc thứ tự cập nhật. Chỉ triển khai nhánh có bằng chứng. Không ép thành công hoặc đồng nhất lỗi tổng hợp với một ngoại lệ cụ thể.
- **Đỏ** với ca đã thu hẹp. **Xanh** khi kết quả hợp lệ được lưu đúng một lần, đúng đề cương qua tải lại và tiếp tục. Với đầu ra sai, vẫn báo đúng nguyên nhân và giữ PDF của bản hợp lệ. Kiểm tạo nháp, `/review`, `/review/stream` và checkpoint `/plan/stream`. Giữ xử lý `unknown_result` và giới hạn gửi.
- Nếu chưa tái hiện được, công bố kết quả chẩn đoán và giữ #648 mở. Không tự chạy thêm Vertex để tìm nguyên nhân. Kiểm staging mới, nếu được yêu cầu sau, phải ghi rõ model, mức suy luận, phiên bản, trạng thái từng bước và kết quả đọc lại.

## Quy trình kiểm thử khi triển khai

1. Mỗi PR bắt đầu từ `origin/dev` vừa xác minh trong checkout sạch. Ghi SHA thực tế. PR phụ thuộc chờ PR trước squash vào `dev` rồi mới cập nhật nền. Chạy ca hồi quy mới trước sửa, lưu tên, lệnh, lý do đỏ và chạy lại nguyên kỳ vọng sau sửa. Nếu đã xanh, điều chỉnh giả thuyết. Không coi lỗi thiết lập là bằng chứng.
2. Không sao chép hoặc nạp `.env`. Kiểm tra vị trí SQLite và dataset trong thư mục tạm trống. Dùng fixture `project_client`, provider và transport giả. Chặn gọi AI qua mạng, nạp thông tin xác thực thật và gửi trace ngoài máy. Không thay IAM, billing, giới hạn, model mặc định, chế độ suy luận hay cấu hình staging.
3. Từ `backend/` chạy nhóm tương ứng. Thêm ca mới vào các bộ hiện có hoặc tệp riêng rồi bổ sung tên vào lệnh trước khi ghi kết quả.

```sh
export PYTHON_DOTENV_DISABLED=1 AUTH_MODE=local AI_PROVIDER=disabled DATASET_RECORDING=off
# PR 1 · #648
python -m pytest -q tests/test_completed_critic_failures.py tests/test_draft_progress.py tests/test_plan_review_constraints.py
# PR 2 · #647
python -m pytest -q tests/test_critic_card_alignment.py tests/test_plan_review_constraints.py tests/test_critic_evidence_quotes.py tests/test_scene_count.py
# PR 3 · #297
python -m pytest -q tests/test_outline_cut_handoff.py tests/test_outline_direction_handoff.py tests/test_scene_suggestions.py tests/test_duration_handoff.py
# PR 4 · #297
python -m pytest -q tests/test_outline_cut_handoff.py tests/test_draft_outline_status.py tests/test_draft_runs.py tests/test_scene_outline.py
# PR 5 · #297
python -m pytest -q tests/test_screenplay_writing.py tests/test_short_film_ending.py tests/test_screenplay_pdf.py tests/test_draft_runs.py
# PR 6 · #648
python -m pytest -q tests/test_gemini_provider.py tests/test_completed_critic_failures.py tests/test_story_plan_review_contract.py tests/test_plan_review_constraints.py tests/test_draft_runs.py
# Sau nhóm mục tiêu
python -m pytest -q
```

4. Từ `frontend/` cài theo lockfile, chạy `pnpm typecheck && pnpm lint && pnpm test && pnpm build && git diff --check`. Với luồng kịch bản, theo [workflow mobile](../../../.github/workflows/screenplay-mobile.yml) để build với API cục bộ cổng 8034, khởi động [fixture](../../../backend/tests/ui_workspace_fixture.py) và giao diện cổng 3034, xác nhận `FIRSTFRAME_QA_DIRECTORY` trỏ đúng thư mục tạm, rồi chạy `pnpm test:browser:screenplay-mobile` ở 320 và 390 px. Nếu thay giao diện, kiểm thêm desktop, bàn phím, thông báo lỗi và tiêu điểm.
5. Từ gốc repo chạy `git diff --check origin/dev...HEAD` và `git diff --numstat origin/dev...HEAD`. Đối chiếu giới hạn dòng trên GitHub. Điền mẫu PR và dẫn chứng đúng SHA, tự review, chờ CI áp dụng. Kiểm tra phiên bản hướng dẫn và cấu hình để checkpoint cũ vẫn đọc được, khi không tương thích thì chặn tiếp tục trước khi gửi.
6. Nếu phát hiện lỗi sau tích hợp, hoàn tác phần phụ thuộc theo thứ tự ngược. Không xóa lịch sử, sửa ngầm bản nháp, tạo lại góp ý hay nâng cấp billing. Chạy lại ca gây lỗi và một luồng hợp lệ bằng dữ liệu giả. Tách báo cáo bằng chứng đã có khỏi các bước chưa thực hiện.

## Nhật ký triển khai

- **PR 1 · #648** · Nền `941dd63`, mã `81bb702ac3847af7b2dffc087a13474592ceca15`. Chạy `python -m pytest -q tests/test_plan_review_diagnostics.py` trước sửa, 10 ca trượt vì thiếu `plan_review_failure`. Sau sửa, 234 ca liên quan đạt. Toàn backend đạt 4.724 ca, bỏ qua 1 hợp đồng cũ, 7 cảnh báo Pydantic. Frontend đạt typecheck, lint, 47 bộ test, build và 56/56 ca mobile. Dùng SQLite tạm, tắt dotenv và provider giả.
- **Đầu vào cho PR 6** · Trên bản nền, thử ngắt ngay sau khi lưu phản hồi `evaluation` vào nhật ký nhưng trước khi ghi `plan_review_result`. Sau khi khởi động lại và tiếp tục, FirstFrame trả `review_unavailable`. Đối chứng không ngắt lưu được góp ý. Cả hai chỉ gửi một yêu cầu đánh giá. Chưa có bằng chứng lượt Flash MINIMAL trước đây từng bị ngắt.

- **[PR 1 · #649](https://github.com/thomasMinh1995/firstframe-ai/pull/649)** · Đã tự rà và đạt 4/4 kiểm tra trên `2369fdf23403bbaafe76d784b0eb09858483432c`. Đã squash vào `dev` tại [`e16af50`](https://github.com/thomasMinh1995/firstframe-ai/commit/e16af50016478ec06f96a9732ef56b63fe426cab). [Staging](https://github.com/thomasMinh1995/firstframe-ai/actions/runs/50640204635) đang chạy khi ghi nhận.
- **PR 2 · #647** · Nền `e16af50`, mã `ec85dd5112af509286cbc83ab4c62769440927ea`. 34 ca trượt trong `test_critic_scene_count.py` và `test_plan_review_constraints.py`. Sau lần sửa đầu, thêm 6 ca đỏ về cách diễn đạt, ghi chú sản xuất và điểm cắt rõ ràng. Sau sửa, đạt 468 ca liên quan và 4.762 ca toàn backend, bỏ qua 1, 7 cảnh báo. Frontend đạt typecheck, lint, 47 bộ test, build và 56/56 ca mobile. Kiểm bằng phản hồi giả. Không có kết luận mới về tần suất lỗi khi gọi model thật.

- [Staging #649](https://github.com/thomasMinh1995/firstframe-ai/actions/runs/50640204635) đã đạt cả `compose` và `deploy` tại `e16af50`.
- **[PR 2 · #650](https://github.com/thomasMinh1995/firstframe-ai/pull/650)** · Đã tự rà và đạt 4/4 kiểm tra trên `979d5f802b049cb3bf0f3983db6ab3fcc4a4f23e`. Đã squash vào `dev` tại [`a907b1b`](https://github.com/thomasMinh1995/firstframe-ai/commit/a907b1b16c91bb4abdbf246fb03200dccdf5a3ea). [Staging](https://github.com/thomasMinh1995/firstframe-ai/actions/runs/50641664534) đang chạy khi ghi nhận.
- **PR 3 · #297** · Nền `a907b1b`, mã `5661813a734fabfe462f99ddc52002c4376eacf0`. 5 ca chọn lọc của `test_author_action_sequence.py` trượt vì chưa nhận ra nguồn văn xuôi và vẫn chuyển bản sai thứ tự cho Critic. Đã kiểm thêm cách diễn đạt, ý định, lời kể và câu trả lời mới. Sau sửa đạt 617 ca liên quan, 4.796 ca toàn backend, bỏ qua 1, 7 cảnh báo. Frontend đạt typecheck, lint, 47 bộ test, build và 56/56 ca mobile. Phát lại ba đề cương cũ ngoại tuyến. Bản kết hợp có hành động trước khi vào cảnh. Đề cương thiếu chi tiết vẫn truyền mốc từ tác giả sang dàn cảnh.

- [Staging #650](https://github.com/thomasMinh1995/firstframe-ai/actions/runs/50641664534) đã đạt cả `compose` và `deploy` tại `a907b1b`.
- **[PR 3 · #651](https://github.com/thomasMinh1995/firstframe-ai/pull/651)** · Đã tự rà và đạt 4/4 kiểm tra trên `cffe90cd608f25c73dade0a14867f9cca2e00eca`. Đã squash vào `dev` tại [`08fe706`](https://github.com/thomasMinh1995/firstframe-ai/commit/08fe7064a3404ae09d4359e79d5a8115e66f381a). [Staging](https://github.com/thomasMinh1995/firstframe-ai/actions/runs/50643175956) đang chạy khi ghi nhận.
- **PR 4 · #297** · Nền `08fe706`, mã `96f70bcc06844ba8e33cf5896bd80efe0d8b5a71`. 32 ca trượt và 18 ca đạt trước sửa trong `test_outline_action_sequence.py`. Sau khi sửa cả đường giữ cảnh đã đạt và lỗi hồi quy đọc danh sách nhân vật quá sớm, đạt 660 ca liên quan và 4.846 ca toàn backend, bỏ qua 1, 7 cảnh báo. Frontend đạt typecheck, lint, 47 bộ test, build và 56/56 ca mobile. Phát lại dàn cảnh cũ ngoại tuyến. Flash-Lite và cấu hình kết hợp bị chặn ở cảnh đầu. Dàn cảnh MINIMAL có dụng cụ nhưng thiếu hành động ở cảnh sau, dù kịch bản sau cùng có thực hiện.

- [Staging #651](https://github.com/thomasMinh1995/firstframe-ai/actions/runs/50643175956) đã đạt cả `compose` và `deploy` tại `08fe706`.
- **[PR 4 · #652](https://github.com/thomasMinh1995/firstframe-ai/pull/652)** · Đã tự rà và đạt 4/4 kiểm tra trên `3a2b8e1a631855a852c5a032e6b8f37f33d425d5`. Đã squash vào `dev` tại [`180e7a3`](https://github.com/thomasMinh1995/firstframe-ai/commit/180e7a345d064386044fe6e8e582dfb8c5144783). [Staging](https://github.com/thomasMinh1995/firstframe-ai/actions/runs/50644764939) đang chạy khi ghi nhận.
- **PR 5 · #297** · Nền `180e7a3`, mã `45efd4468da33f955ddd5669f32494d950b7883b`. Trước sửa, 20/24 ca trong `test_writer_action_sequence.py` trượt. Bổ sung 2 ca đổi sai địa điểm trong tiêu đề. Sau sửa, 26/26 ca mới và 1.218 ca liên quan đạt, gồm kiểm PDF được chọn sau khi tác giả sửa bản đang viết. Toàn backend đạt 4.872 ca, bỏ qua 1, 7 cảnh báo. Frontend đạt typecheck, lint, 47 bộ test, build và 56/56 ca mobile. Phát lại bản xem trước ngoại tuyến, Flash-Lite và cấu hình kết hợp bị chặn ở cả hai cảnh, kịch bản Flash MINIMAL qua được bước này. Chưa đo diễn xuất hay gọi AI thật.

- [Staging #652](https://github.com/thomasMinh1995/firstframe-ai/actions/runs/50644764939) đã đạt cả `compose` và `deploy` tại `180e7a3`.
- **[PR 5 · #653](https://github.com/thomasMinh1995/firstframe-ai/pull/653)** · Đã tự rà và đạt 4/4 kiểm tra trên `065739a9fe39d6d37f89005698d61c32a35accd4`. Đã squash vào `dev` tại [`f8eea02`](https://github.com/thomasMinh1995/firstframe-ai/commit/f8eea02a7a707a4faec0056bbb23890e3f8b0a94). [Staging](https://github.com/thomasMinh1995/firstframe-ai/actions/runs/50646220116) đang chạy khi ghi nhận.
- **PR 6 · #648** · Nền `f8eea02`, mã `2d0aca390594d7929fce2bd363bb5d1cee244eb5`. Trước sửa, 19/31 ca của `test_recover_plan_review.py` trượt trên bản vừa squash. Sau sửa đạt 31/31 ca mới và 777 ca liên quan. Toàn backend đạt 4.903 ca, bỏ qua 1, 7 cảnh báo. Frontend đạt typecheck, lint, 47 bộ test, build và 56/56 ca mobile. Sáu ca bổ sung dùng đề bài gốc, chặn mạng và thay model bằng phản hồi giả, đạt 6/6. Chỉ khẳng định lỗi khi tiến trình dừng giữa hai lần ghi. Lượt MINIMAL trước đây chưa rõ nguyên nhân.

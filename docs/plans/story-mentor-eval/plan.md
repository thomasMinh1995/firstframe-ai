# Đánh giá và cải thiện Story Mentor

Hai issue con thuộc [#96](https://github.com/thomasMinh1995/firstframe-ai/issues/96). [#498](https://github.com/thomasMinh1995/firstframe-ai/issues/498) và [#499](https://github.com/thomasMinh1995/firstframe-ai/issues/499). Base `dev`, mốc đã kiểm `a67f2069b91bf9b80ca9cd0bb663876d104cbf12`. Cập nhật SHA khi bắt đầu mỗi nhánh.

Mục tiêu là giúp người viết làm rõ ý tưởng mà vẫn giữ đúng điều họ muốn kể. Chỉ làm bước Làm rõ. Dùng [checklist hiện có](../../prompt-evaluation.md) và [plan chất lượng kịch bản](../screenplay-quality-and-feedback.md). Không thêm UI, DB, dịch vụ hay AI chấm tự động.

## 1. #498 · So sánh hai phiên bản Story Mentor trên cùng bộ ca

- Loại `feat` · `feat/story-mentor-eval` → `dev` · [Mẫu PR 1](pr-1-body.md) · dự kiến 300–440 dòng thêm và xóa.
- Dùng lại 20 ca v0.1, khóa chấm, phiếu và cách cộng điểm có sẵn. Bổ sung hướng dẫn vào checklist. Chỉ gửi đầu vào cho model.
- Dùng `prompt_overrides` và `analyze()` hiện có để lấy phản hồi A/B cho từng ca. Ghép cặp theo mã ca và lượt. Ghi model, cấu hình, mã băm prompt và lỗi. Người đọc đánh dấu lỗi kèm trích đoạn.
- Nghiệm thu khi có thể chạy thử ngoại tuyến bằng provider giả, đọc được vi phạm G1–G5, hỏi trúng, biết dừng và chất lượng từng câu. Lỗi 503 hoặc thiếu lượt được ghi riêng. Giữ nguyên prompt sản phẩm.
- Đỏ → xanh từ `backend/` với `python -m pytest -q tests/test_story_mentor_eval.py`. Test mới phải phát hiện thiếu chức năng ghép cặp trước khi triển khai. Sau đó kiểm cùng đầu vào, hai prompt riêng, không lộ đáp án, ca thiếu và 0 câu hỏi.

Kết quả #498 trên nền `a67f206` — đỏ do thiếu `scripts.story_mentor_eval`, xanh 13 test đánh giá, nạp prompt và hội thoại. Frontend qua typecheck, lint, 40 bộ test và build. [Cách chạy](../../prompt-evaluation.md).

## 2. #499 · Giữ đúng ý tác giả và hỏi đúng lúc ở bước Làm rõ

- Loại `fix` · `fix/story-mentor-intent` → `dev` · [Mẫu PR 2](pr-2-body.md) · dự kiến 40–100 dòng thêm và xóa. Bắt đầu sau khi PR 1 vào `dev`.
- So A hiện tại với B chỉ sửa [prompt Story Mentor](../../../domains/short-film/prompts/story_mentor_prompt.md). Giữ nguyên model, cấu hình, đầu vào và giới hạn 0–3 câu. Không đưa đáp án hoặc tên ca vào prompt.
- Kiểm nhanh V1/V2 để phân biệt mẹ nhắc và mẹ nhờ, M2 để giữ kết mở, M3 để hỏi đúng mâu thuẫn. Nếu B không cải thiện thì giữ A.
- Trước khi chọn B, đối chiếu đủ 20 ca theo từng lượt. Đề xuất mỗi lượt không vi phạm G1–G5, hỏi trúng 6/6 ASK, dừng 7/7 STOP. Bảy FLEX cho phép 0 câu. Đọc lại các ca giảm điểm. Chọn B khi sửa được lỗi mục tiêu và không phát sinh lỗi mới. Nếu thiếu dữ liệu, ghi chưa đủ kết luận.
- Đỏ → xanh bằng phản hồi thực trên cùng ca theo [checklist](../../prompt-evaluation.md), lặp 3 lần trong kiểm tra cuối. Ghi đúng kết quả nếu không tái hiện được lỗi ở A. Kiểm hợp đồng riêng từ `backend/` bằng `python -m pytest -q tests/test_prompt_overrides.py tests/test_clarification_conversation.py`. Provider giả không chứng minh chất lượng sáng tác.

Khi triển khai, dùng môi trường QA cách ly, dữ liệu giả lập và hạn mức đã duyệt. Mỗi PR tối đa 499 dòng thêm và xóa, kể cả tài liệu và test. Kiểm từ `frontend/` bằng `pnpm typecheck && pnpm lint && pnpm test && pnpm build && git diff --check`. Rà lại `git diff --numstat origin/dev...HEAD` trước khi mở PR.

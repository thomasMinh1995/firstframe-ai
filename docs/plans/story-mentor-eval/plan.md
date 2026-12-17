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

- Loại `fix` · `fix/story-mentor-intent` → `dev` · [Mẫu PR 2](pr-2-body.md) · dự kiến 100–140 dòng thêm và xóa. Bắt đầu sau khi PR 1 vào `dev`.
- So A hiện tại với B chỉ sửa [prompt Story Mentor](../../../domains/short-film/prompts/story_mentor_prompt.md). Giữ nguyên model, cấu hình, đầu vào và giới hạn 0–3 câu. Không đưa đáp án hoặc tên ca vào prompt.
- Kiểm nhanh V1/V2 để phân biệt mẹ nhắc và mẹ nhờ, M2 để giữ kết mở, M3 để hỏi đúng mâu thuẫn. Nếu B không cải thiện thì giữ A.
- Trước khi chọn B, đối chiếu đủ 20 ca theo từng lượt. Đề xuất mỗi lượt không vi phạm G1–G5, hỏi trúng 6/6 ASK, dừng 7/7 STOP. Bảy FLEX cho phép 0 câu. Đọc lại các ca giảm điểm. Chọn B khi sửa được lỗi mục tiêu và không phát sinh lỗi mới. Nếu thiếu dữ liệu, ghi chưa đủ kết luận.
- Đỏ → xanh bằng phản hồi thực trên cùng ca theo [checklist](../../prompt-evaluation.md), lặp 3 lần trong kiểm tra cuối. Ghi đúng kết quả nếu không tái hiện được lỗi ở A. Kiểm hợp đồng riêng từ `backend/` bằng `python -m pytest -q tests/test_prompt_overrides.py tests/test_clarification_conversation.py`. Provider giả không chứng minh chất lượng sáng tác.

Khi triển khai, dùng môi trường QA cách ly, dữ liệu giả lập và hạn mức đã duyệt. Mỗi PR tối đa 499 dòng thêm và xóa, kể cả tài liệu và test. Kiểm từ `frontend/` bằng `pnpm typecheck && pnpm lint && pnpm test && pnpm build && git diff --check`. Rà lại `git diff --numstat origin/dev...HEAD` trước khi mở PR.

## Bằng chứng triển khai

- [#500](https://github.com/thomasMinh1995/firstframe-ai/pull/500) của #498 đã qua backend, frontend, browser và mobile ở `141de19`. Squash vào `dev` tại `3b55e1061067fd890033137969199e9a36d5ac7f`, cũng là nền #499.
- #499 chỉ sửa prompt mặc định. So sánh bằng CLI của #498 trong container tạm trên staging, không gắn dữ liệu web. Image `a67f206` có cùng backend, dependency và prompt gốc với `3b55e10`. Đã kiểm diff trước khi đo. Model `gemini-3.5-flash-lite`, tối đa 1.536 token đầu ra mỗi yêu cầu. A và B dùng cùng cấu hình và từng cặp đầu vào.
- Lỗi tái hiện ở V1 với A ghi “theo lời mẹ dặn”. B giữ “Mẹ nhắc muốn ăn vải đầu mùa” và “buộc lại”. V2 có lời nhờ rõ ràng nên phải giữ. M2 cần dừng. M3 cần hỏi về căn hộ và sân bay.
- Bản thử trước hỏi đúng 6/6 và dừng đúng 7/7 nhưng trích sai lời thoại trong ghi chú N5. Đã loại bản đó. Bản sau chỉ trích câu khóa ở tóm tắt. Giữ riêng các lần dò lỗi và thử Qwen cục bộ, không cộng vào số liệu Gemini bên dưới.
- Chấm bằng cách đối chiếu từng đầu ra với brief và khóa chấm. Codex đọc các phản hồi, chưa có người chấm độc lập. Mỗi lượt thiếu do 503 được ghi riêng. Nếu một phản hồi bị lỗi, cả cặp được chạy lại.

### Kết quả #499 · giữ A trên dev

| Ba lượt, mỗi lượt 20 ca | A hiện hành | B đề xuất |
|---|---:|---:|
| Lượt vi phạm G1–G5 | 9/60 | 0/60 |
| Hỏi trúng ASK | 14/18 | 17/18 |
| Dừng đúng STOP | 19/21 | 21/21 |
| Câu hỏi hữu ích | 26/38 | 19/22 |

B trượt X2 ở lượt 3. Tác giả cân nhắc giấu tên người gửi hoặc cho biết chắc tên. Câu hỏi đổi vế sau thành “đoán được qua các chi tiết ngầm”. Hai lượt trước B hỏi trúng. B cũng có lỗi chữ ở V2 lượt 2. Không chọn B làm mặc định khi chưa đạt đủ ba lượt. Biến thể thử thêm vẫn mặc định sẽ tiết lộ danh tính, đã loại.

Vòng đo chính có 133 lần gọi gồm 10 lỗi 503 và 3 phản hồi lẻ bị loại khi ghép lại. Còn đủ 60 cặp. A và B là SHA-256 của nội dung prompt sau khi loại khoảng trắng đầu cuối, lần lượt `9b40c47917c2` và `2bd3a5f3a5aa` (12 ký tự đầu).

Kiểm ở worktree cách ly, tắt dotenv và dùng SQLite tạm. Đạt 16 test liên quan, toàn backend 4.161 đạt và 1 bỏ qua. Frontend qua typecheck, lint, 40 bộ test, build và kiểm tra diff. Dự toán đã cập nhật theo diff thực tế trong [mẫu PR 2](pr-2-body.md).

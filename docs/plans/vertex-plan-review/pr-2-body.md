# Đối chiếu từng lựa chọn sau khi Gemini đề xuất sửa đề cương

Closes #630

`fix/gemini-plan-review-constraints` → `dev` · Fix · Sau [PR #633](https://github.com/thomasMinh1995/firstframe-ai/pull/633) · Nền `2c62fda6a3f03994dd077d2302e24a9e12f96412`. [Kế hoạch](https://github.com/thomasMinh1995/firstframe-ai/blob/dev/docs/plans/vertex-plan-review/plan.md) · +204 / −53 = 257 dòng.

## Phạm vi

- Với thẻ góp ý của Gemini, tách bản gốc và kết quả sau sửa trong cả tiếng Việt và Anh. Đối chiếu từng lựa chọn trên đúng phương án cuối. Việc lời sửa không nhắc lại một lựa chọn chưa đủ để kết luận có xung đột.
- Dùng cùng hướng dẫn một lần cho Vertex AI và Gemini Developer API dù cờ song ngữ bật hay tắt. Giữ nguyên hướng dẫn cho provider khác, schema, kiểm tra trích dẫn, nội dung, số lượt và giới hạn đầu ra.
- Chỉ thêm dấu kiểm tra phiên bản hướng dẫn vào cấu hình tạo nháp có Gemini phụ trách đề cương. Khi mở lượt cũ thiếu dấu này hoặc có phiên bản khác, tác giả vẫn đọc được bản lưu. Hệ thống chặn tiếp tục với `configuration_changed` và không tự gọi lại.
- Giữ nguyên provider, cờ triển khai, IAM và billing. Có thể hoàn tác PR 2 riêng, giữ chẩn đoán của PR 1.

## Bằng chứng

- RED tại `2c62fda` với `python -m pytest -q tests/test_plan_review_constraints.py`. Chín ca trượt và 25 ca đạt. Thiếu chỉ dẫn khi tắt cờ, chưa phân biệt phần không thay đổi khi bật cờ, chưa chặn tiếp tục với chỉ dẫn cũ.
- GREEN với 44 ca mục tiêu sau khi thêm đối chứng, 332 ca khi chạy cùng nhóm hồi quy trong kế hoạch. Bao gồm xung đột ở một lựa chọn khác, chưa chắc chắn, sai nguồn, buộc thoại, kéo dài kết, trường hợp hợp lệ, tiếp tục và không gửi lại. Chạy toàn bộ backend với `python -m pytest -q` được 4.649 ca đạt. Một ca bỏ qua ở `test_harness_reference_experiment.py` do hợp đồng cũ và 7 cảnh báo Pydantic ở `test_short_film_ending.py` đều giống bản nền khi kiểm lại hai tệp.
- Tám cặp yêu cầu giả lập trước và sau thay đổi chỉ khác `systemInstruction`. Khi bật/tắt cờ, tiếng Việt tăng 344/736 ký tự và tiếng Anh tăng 367/797 ký tự. Không suy ra chi phí hoặc tỷ lệ giảm lỗi thật từ dữ liệu này.
- Đạt `pnpm typecheck && pnpm lint && pnpm test && pnpm build && git diff --check` (47 bộ test frontend). SQLite tạm, tắt dotenv, chặn kết nối AI. Không thử sinh thật hoặc nâng cấp billing.

## 13. [#356](https://github.com/thomasMinh1995/firstframe-ai/issues/356) · Giữ dẫn chứng hợp lệ và cách ly phản hồi Critic không dùng được

`fix/isolate-unusable-critic-feedback-in-gemini-drafts` → dev · Dự kiến 462 dòng thêm và xóa

Refs #356 · Nền ___

Tái hiện lời ép sửa khi chính thẻ đang chưa chắc. Chỉ giữ nhận xét đủ căn cứ sau khi kiểm lại toàn bộ lựa chọn. Phân biệt phản hồi Gemini đã trả xong nhưng sai cấu trúc ở Critic tùy chọn với lời gọi mất kết quả. Ghi nhận lỗi và ngân sách, không gửi lại hoặc nhận xét đạt, tiếp tục bước độc lập nếu đủ điều kiện. Vẫn dừng khi timeout, chưa rõ kết quả, từ chối an toàn, quá hạn mức hoặc bước bắt buộc lỗi. Kiểm cả sau khởi động lại.

- `python -B -m pytest -q tests/test_completed_critic_failures.py` · đỏ ___ · xanh ___
- Backend, frontend, mobile và môi trường cô lập ___
- `git diff --check origin/dev...HEAD` và `git diff --numstat origin/dev...HEAD` ___
- Chờ nghiệm thu trước khi dùng `Closes #356`.

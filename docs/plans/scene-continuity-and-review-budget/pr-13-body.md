## Giữ dẫn chứng hợp lệ và cách ly phản hồi Critic không dùng được

Refs #356 · `fix/isolate-unusable-critic-feedback-in-gemini-drafts` → dev `d2468d8f821be2b099c2a026a9c6524aa2170fa0` · Dự toán 462 dòng.

Tách yêu cầu sửa chưa chắc khỏi nhận xét có trích dẫn. Kiểm lại toàn bộ thẻ, nhãn, quyết định và quan hệ với tác giả trước khi cho xem. Một phản hồi Critic tùy chọn đã nhận đủ nhưng sai cấu trúc được ghi cảnh báo và lưu mã băm. Vẫn tính vào ngân sách. Không gửi lại hoặc coi là đạt. Giữ nguyên khóa khi mất kết quả, có dấu hiệu chặn an toàn, bị cắt hoặc lỗi ở bước bắt buộc.

- `python -B -m pytest -q tests/test_completed_critic_failures.py` · Đỏ 12/57 trên bản nền. Sau sửa đạt 57/57 và 474/474 bài liên quan. Có kiểm SQLite sau gián đoạn, lỗi 429/503, giới hạn và lọc dữ liệu trên trace.
- `python -B -m pytest -q` · Backend đạt 3.766 bài, bỏ qua 1 bài lịch sử. Checkout sạch, tắt dotenv, SQLite và dataset tạm.
- Phát lại Chiếc khóa kéo ở c301fd2 với đúng đầu vào, prompt và schema. 6/6 nguồn khớp, giữ nhận xét chưa chắc, bỏ chỉ thị sửa. Với Chiếc cúc áo, dùng đúng khóa yêu cầu và phản hồi lỗi mô phỏng vì thiếu nội dung thô. Hai lần xử lý chỉ gửi một lần, không lưu lời góp ý. Dữ liệu cũ mất kết quả vẫn bị khóa. Chờ chạy mới trên staging.
- `npm ci` và `pnpm typecheck && pnpm lint && pnpm test && pnpm build && git diff --check` đạt. Chrome với fixture ở 320 và 390 px đạt 50/50.
- `git diff --check origin/dev...HEAD` và `git diff --numstat origin/dev...HEAD` · 352 dòng thay đổi, thêm 332, xóa 20. Đối chiếu lại trên GitHub trước khi squash.
- Chờ nghiệm thu staging trước khi dùng `Closes #356`. Giữ Gemini không gắn billing.

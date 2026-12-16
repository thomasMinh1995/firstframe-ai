## Nhận diện động tác đã dừng và lời dẫn có đúng người nói

Refs #352 · `fix/recognize-performed-stops-and-named-speakers` → dev `01b38bb94a3f5301b9ec5788137b9a948c9b06c6` · Dự toán 365 dòng.

Khi mô hình tả nới tay và dừng hẳn, chỉ khôi phục mốc dừng đã chốt nếu đúng người kéo hai lần trên cùng bộ phận và khóa còn mắc. Giữ hành động nhìn vật rồi ngẩng đầu của người hỏi và tách đúng người nghe. Áp dụng vào đề xuất mới, giữ nguyên các bước kiểm chứng trước Writer.

- `python -B -m pytest -q tests/test_closing_performance.py` · Đỏ 24/82 bài trên nền trước sửa, gồm API trả 422. Sau sửa đạt 82/82 và 321/321 bài liên quan.
- `python -B -m pytest -q` · Backend đạt 3.504 bài, bỏ qua 1 bài lịch sử. Checkout sạch, tắt dotenv, SQLite và dataset tạm.
- Phát lại hai ứng viên từ trace c63405afa5ac603124347aaf716df9d0. Cả hai giữ nguyên diễn tiến tới câu cuối cảnh một. Với phản hồi đầu, cả hai cảnh được gửi sang khâu kiểm mốc cắt sau đúng một lần sinh. Phép thử dừng ngay tại đây, chưa có phản hồi kiểm mới.
- `npm ci` và `pnpm typecheck && pnpm lint && pnpm test && pnpm build && git diff --check` đạt. Chrome với fixture ở 320 và 390 px đạt 50/50.
- `git diff --check origin/dev...HEAD` và `git diff --numstat origin/dev...HEAD` · 260 dòng thay đổi, thêm 258, xóa 2. Đối chiếu lại trên GitHub trước khi squash.
- Chờ nghiệm thu staging trước khi dùng `Closes #352`. Giữ Gemini không gắn billing.

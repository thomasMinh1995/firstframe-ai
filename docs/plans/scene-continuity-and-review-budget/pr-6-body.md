## Kiểm hai lần kéo và khóa đúng lúc ngừng tay

Refs #352 · `fix/verify-slider-pulls-before-hand-stop` → dev `732b99a24424bc3401556884a489fab0eb527a7a` · Dự toán 360 dòng.

Đếm thao tác bằng ngón tay đúng người và báo rõ phần thừa sau mốc. Chỉ căn lại câu kết của dàn cảnh sinh mới khi có một người, mốc ngừng tay xác định, đủ hai lần kéo đúng bộ phận và bằng chứng ngay trước đó cho thấy khóa còn vướng. Bảo toàn các cảnh đã đạt, giữ kiểm tra trên bản lưu và chuyển đề xuất qua bộ kiểm trước Writer.

- `python -B -m pytest -q tests/test_stopped_slider.py` · Đỏ 51/61 trên nền trước sửa. API lặp đề xuất rồi trả 422. Sau sửa đạt 61/61 và 343/343 bài liên quan, chỉ sinh một lần trước khi kiểm cắt trong ca API.
- `python -B -m pytest -q` · Backend đạt 3.329 bài, bỏ qua 1 bài lịch sử. Checkout sạch, tắt dotenv, SQLite và dataset tạm.
- Phát lại ngoại tuyến cả hai ứng viên bị chặn trên 732b99a. Đều giữ nguyên năm câu đầu và dừng ở mốc đã chốt. Đã tới yêu cầu kiểm dàn cảnh, chưa xác nhận kết quả kiểm độc lập hoặc PDF.
- `npm ci` và `pnpm typecheck && pnpm lint && pnpm test && pnpm build && git diff --check` đạt. Chrome với fixture ở 320 và 390 px đạt 50/50.
- `git diff --check origin/dev...HEAD` và `git diff --numstat origin/dev...HEAD` · 280 dòng thay đổi, thêm 272, xóa 8. Đối chiếu lại trên GitHub trước khi squash.
- Chờ nghiệm thu staging trước khi dùng `Closes #352`. Giữ Gemini không gắn billing.

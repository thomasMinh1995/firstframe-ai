## Phát triển phần thân trong thời lượng đã chọn

Refs #297 · `fix/develop-performable-beats-within-scene-budget` → dev `8b5361b9987b2df3b88da50a3646078221ec0e12` · Dự toán 430 dòng.

Writer Gemini gắn phần diễn với mã từng hành động trước mốc chốt. Chỉ mời thêm cử chỉ ở nhịp cho phép. Giữ thứ tự, khoảng lặng, lượt đáp, không kéo dài điểm cắt. Kiểm các dạng ngắn hơn tại chỗ trước khi gửi. Vẫn đọc được phản hồi cũ. Ước lượng sau lọc là tín hiệu để đọc lại, chưa phải thời lượng diễn thực tế.

- `python -B -m pytest -q tests/test_performable_scene_time.py` · Đỏ 21/31 bài trên nền cũ. Sau sửa đạt 31/31 và 580/580 bài liên quan. Đã kiểm tên theo nguồn, HTTP giả lập, cảnh 12 hành động sát trần và kết quả tức thì.
- `python -B -m pytest -q` · Backend đạt 3.235 bài, bỏ qua 1 bài lịch sử. Checkout sạch, tắt dotenv, SQLite và dataset tạm.
- Dựng lại bốn yêu cầu từ hai nháp cũ, kích thước từ 4.677 đến 10.125 byte, dưới trần 12.000. Ánh xạ dữ liệu cũ chỉ giữ 4 câu diễn, chưa đủ thời lượng. Cần chấm lại dữ liệu sinh mới, tách thời gian đọc thoại và thời gian thực hiện hành động.
- `npm ci` và `pnpm typecheck && pnpm lint && pnpm test && pnpm build && git diff --check` đạt. Chrome với fixture ở 320 và 390 px đạt 50/50.
- `git diff --check origin/dev...HEAD` và `git diff --numstat origin/dev...HEAD` · 354 dòng thay đổi, thêm 326, xóa 28. Đối chiếu lại trên GitHub trước khi squash.
- Chờ nghiệm thu staging trước khi dùng `Closes #297`. Giữ Gemini không gắn billing.

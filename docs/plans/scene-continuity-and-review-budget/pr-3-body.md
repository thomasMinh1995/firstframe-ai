## Giữ đúng thứ tự và loại thao tác bị ghép hai lần

Refs #297 · `fix/check-action-order-before-screenplay-handoff` → dev `64f6ae0dd2197620c9db2c218059dac21c25d6df` · Dự toán 370 dòng.

So hành động ở chỗ nối phần thân. Chỉ bỏ lần đặt trùng khi nhận diện được người, vật và vị trí. Giữ lần lặp có chủ ý và hành động tiếp theo. Bổ sung động từ còn thiếu khi thao tác tay sinh mới đã có chủ thể rõ. Lời dẫn trước một nhịp chỉ dùng những gì đã có ở nhịp trước. Không thay câu thoại cuối.

- `python -B -m pytest -q tests/test_performed_action_order.py` · Đỏ 22/53 bài trên nền cũ. Sau sửa đạt 53/53 và 394/394 bài liên quan. Thêm bốn phản ví dụ khi tự review, kiểm lại thay đổi người nhận và cách đặt.
- `python -B -m pytest -q` · Backend đạt 3.204 bài, bỏ qua 1 bài lịch sử. Checkout sạch, tắt dotenv, SQLite và dataset tạm.
- Phát lại ngoại tuyến phản hồi cũ trên dàn cảnh đã qua bản sửa cho đúng một lần đặt áo ở phần thân. Hai khối 1 và 7 của cảnh hai không còn thấy kết quả trước thao tác. Cảnh một của mỗi phim có thay đổi đầu vào, hai cảnh sau giữ băm đầu vào, prompt và schema Writer. Hai câu khóa không đổi. Đo riêng thời lượng sau khi phát triển phần thân.
- `npm ci` và `pnpm typecheck && pnpm lint && pnpm test && pnpm build && git diff --check` đạt. Chrome với fixture ở 320 và 390 px đạt 50/50.
- `git diff --check origin/dev...HEAD` và `git diff --numstat origin/dev...HEAD` · 312 dòng thay đổi, thêm 303, xóa 9. Đối chiếu lại trên GitHub trước khi squash.
- Chờ nghiệm thu staging trước khi dùng `Closes #297`. Giữ Gemini không gắn billing.

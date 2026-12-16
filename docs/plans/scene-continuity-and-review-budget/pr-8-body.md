## Làm rõ phản ứng trong phần thân trước điểm dừng

Refs #297 · `fix/guide-story-turn-before-locked-actions` → dev `71ef6e3a01ccb69ba16aa3291eefea225424f8cd` · Dự toán 360 dòng.

Khi thời lượng và diễn biến đã chốt, Planner có thể dùng hành động phối hợp nhỏ làm bước ngoặt. Giữ hành động chuẩn bị trước khi thử chung. Ghép việc đỡ vật cùng lúc với thao tác, trước khi đặt vật đã sửa xuống. Giữ yêu cầu duyệt với phần thân bỏ trống hay kết quả mâu thuẫn. Kiểm thứ tự tại nguồn chuyển cho Critic và dàn cảnh. Không chèn thêm thoại hoặc thay mẫu dùng chung.

- `python -B -m pytest -q tests/test_story_turn_guidance.py` · Đỏ 34/64 bài trên nền trước sửa. Sau sửa đạt 64/64 và 628/628 bài liên quan. Đã thu hẹp điều kiện áp dụng chỉ dẫn sau khi phát hiện hai bài kiểm mã băm Qwen không còn khớp. Giữ nguyên toàn bộ chứng cứ tham chiếu.
- `python -B -m pytest -q` · Backend đạt 3.422 bài, bỏ qua 1 bài lịch sử. Checkout sạch, tắt dotenv, SQLite và dataset tạm.
- Phát lại hai đầu ra đã lưu trên 732b99a. Bản có nhịp phối hợp giữ được hành động mới trước lần kéo thử duy nhất, các phần khác không đổi. Bản trả trống vẫn chờ tác giả. Dựng lại hai yêu cầu lập kế hoạch, giữ nguyên nội dung và schema. Tách riêng kết quả sinh mới trên staging.
- `npm ci` và `pnpm typecheck && pnpm lint && pnpm test && pnpm build && git diff --check` đạt. Chrome với fixture ở 320 và 390 px đạt 50/50.
- `git diff --check origin/dev...HEAD` và `git diff --numstat origin/dev...HEAD` · 330 dòng thay đổi, thêm 316, xóa 14. Đối chiếu lại trên GitHub trước khi squash.
- Chờ nghiệm thu staging trước khi dùng `Closes #297`. Giữ Gemini không gắn billing.

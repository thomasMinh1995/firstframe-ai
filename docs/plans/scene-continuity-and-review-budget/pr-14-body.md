## Giữ hành động phối hợp trước khi đặt đồ và trước khi thử chung

Refs #297 · `fix/keep-the-response-with-the-work-it-supports` → dev `d082af6085610ba276a447d7b6cf9f97f3026e1a` · Dự toán 407 dòng.

Tách nhịp chuẩn bị khỏi ý định thử chung. Đặt phản ứng có mốc đồng thời vào đúng lúc làm việc. Phân biệt người đặt tay và người đặt áo. Chỉ chuyển phần giữ có căn cứ đến đúng một mũi khâu khi người phối hợp bị bỏ khỏi dàn cảnh mới. Kiểm lại ý tác giả kể cả khi diễn đạt có thêm bổ ngữ. Khi mâu thuẫn, giữ quyền quyết định của tác giả.

- `python -B -m pytest -q tests/test_work_response_timing.py` · Đỏ 66/79 trên nền cũ, sau sửa đạt 79/79 và 1.253/1.253 bài liên quan, gồm cả thời gian, lời thoại, điểm dừng và bàn giao trước Writer.
- `python -B -m pytest -q` · Backend đạt 3.845 bài, bỏ qua 1 bài lịch sử. Checkout sạch, tắt dotenv, SQLite và dataset tạm.
- Phát lại hai phản hồi Story Plan c301fd2, giữ các phần khác. Mai giữ vải trước lần kéo thử chung duy nhất. Huy giữ mép áo trong lúc mẹ khâu. Thử riêng bằng dàn cảnh và đầu ra Writer đã lưu của cùng brief ở 01b38bb. Giữ bốn lượt thoại và hai điểm dừng, lời khen sau mũi khâu. Không tính ca phối hợp ngoại tuyến vào điểm staging.
- `npm ci` và `pnpm typecheck && pnpm lint && pnpm test && pnpm build && git diff --check` đạt. Chrome với fixture ở 320 và 390 px đạt 50/50.
- `git diff --check origin/dev...HEAD` và `git diff --numstat origin/dev...HEAD` · 283 dòng thay đổi, thêm 266, xóa 17. Đối chiếu lại trên GitHub trước khi squash.
- Chờ nghiệm thu staging trước khi dùng `Closes #297`. Giữ Gemini không gắn billing.

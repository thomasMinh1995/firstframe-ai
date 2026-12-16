## Giữ nhịp diễn phù hợp bối cảnh và thoại có căn cứ trong phần thân

Refs #297 · `fix/develop-performable-beats-without-anticipating-results` → dev `9fe55f2a8a2e7439e43b421bfaf15f6447279dff` · Dự toán 435 dòng.

Để nhân vật nhận xét sau khi thấy người kia làm việc. Chỉ dời lời tùy chọn qua đúng một hành động khi xác định được người làm và chỗ nói còn trống hoặc có thể đối đáp. Giữ nguyên câu kết, im lặng, trao đổi đã định và câu hỏi. Bỏ lời dẫn kể trước kết quả, giữ cử chỉ dựa trên tư thế, điểm tựa và phản ứng với bạn diễn. Không gọi lại Gemini để sửa thứ tự.

- `python -B -m pytest -q tests/test_scene_development_order.py` · Đỏ 44/81 trên bản nền, sau sửa đạt 81/81 và 923/923 bài liên quan, kể cả cảnh có câu hỏi cuối, trao đổi cần giữ và im lặng.
- `python -B -m pytest -q` · Backend đạt 3.664 bài, bỏ qua 1 bài lịch sử. Checkout sạch, tắt dotenv, SQLite và dataset tạm.
- Phát lại ngoại tuyến hai phản hồi Writer thật ở 01b38bb. Giữ dữ liệu, schema, bốn câu thoại và hai điểm dừng. Đổi chỉ dẫn Writer. Lời khen đứng sau mũi khâu và trước thao tác thắt nút. Giữ 7/30 câu dẫn thay vì 5/30. Cần đo lại thời lượng trên bản sinh mới, không coi số câu là thời lượng diễn.
- `npm ci` và `pnpm typecheck && pnpm lint && pnpm test && pnpm build && git diff --check` đạt. Chrome với fixture ở 320 và 390 px đạt 50/50.
- `git diff --check origin/dev...HEAD` và `git diff --numstat origin/dev...HEAD` · 345 dòng thay đổi, thêm 314, xóa 31. Đối chiếu lại trên GitHub trước khi squash.
- Chờ nghiệm thu staging trước khi dùng `Closes #297`. Giữ Gemini không gắn billing.

## Kiểm phục hồi sau Gemini 429 và 503

Refs #348 · `fix/recover-draft-checkpoints-after-provider-errors` → dev `9485555280160582cae01c83efa52ca9f5e08555` · Dự kiến 350 dòng.

Phân biệt 429 RESOURCE_EXHAUSTED và 503 UNAVAILABLE được Gemini xác nhận với lỗi mạng, phản hồi mâu thuẫn hoặc không rõ kết quả. Giữ đúng mã trong trace đã lọc. Dùng lại Story Plan, dàn cảnh, cảnh đã lưu. Chỉ gửi khi tác giả chọn thử lại trên đúng phiên bản. Không cho phép lượt gửi mới khi đã hết số lần gọi, kể cả khi lượt cuối vừa thành công.

- `python -m pytest -q tests/test_provider_checkpoint_recovery.py`. 33/60 bài mới trượt trên dev. Sau sửa đạt 60/60, 245 bài liên quan. Toàn backend đạt 3.079 bài, bỏ qua một bài lịch sử, 7 cảnh báo. Trước sửa, kiểm tra giao diện trượt ở nhãn và phiên bản cũ. Sau sửa, Chrome ở 320, 390 và 1440 px giữ đúng tiến độ và chỉ gửi một lần sau khi xác nhận.
- Checkout riêng, tắt dotenv, dữ liệu và SQLite tạm. Frontend đạt `pnpm typecheck && pnpm lint && pnpm test && pnpm build && git diff --check`. Kiểm luồng kịch bản ở 320 và 390 px đạt 50/50.
- Kiểm phản hồi mô phỏng qua httpx, API, SQLite, bộ thu trace kiểm thử và Chrome. Không tạo 429 thật. Lượt QA trước trên #467 đã ghi nhận 503 thật trong #460. Giữ #348 mở để đối chiếu các điều kiện vận hành còn lại. [Mã lỗi Gemini](https://aistudio.google.com/docs/troubleshooting).
- Kiểm `git diff --check origin/dev...HEAD` và `git diff --numstat origin/dev...HEAD`. Tổng 436 dòng thay đổi (thêm 408, xóa 28). Soát diff GitHub và CI ở đúng head trước khi squash.

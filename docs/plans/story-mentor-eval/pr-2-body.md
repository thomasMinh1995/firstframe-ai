## Giữ đúng ý tác giả và hỏi đúng lúc ở bước Làm rõ

Closes #499 · Liên quan #96 · `fix/story-mentor-intent` → `dev`

**Giữ PR ở dạng nháp.** B còn trượt 1/18 lần cần hỏi và chưa đạt điều kiện thay A.

- Nền `3b55e1061067fd890033137969199e9a36d5ac7f`, container QA tách biệt trên staging. Gemini 3.5 Flash Lite, 20 ca × 3 lượt. A `9b40c47917c2`, B `2bd3a5f3a5aa` theo SHA-256 sau khi bỏ khoảng trắng đầu cuối.
- V1 tái hiện “theo lời mẹ dặn” ở A trong hai lượt. B giữ “mẹ nhắc” cả ba lượt, giữ lời nhờ ở V2, dừng ở M2 và hỏi về giới hạn quay ở M3.
- Vi phạm G1–G5 từ 9/60 xuống 0/60. ASK từ 14/18 lên 17/18. STOP từ 19/21 lên 21/21. FLEX cho phép dừng. Chạy lại các cặp gặp 503, đủ 60 cặp. Codex đối chiếu thủ công theo khóa chấm, chưa có người đọc độc lập.
- X2 lượt 3 vẫn chuyển “biết chắc” thành “đoán được”. V2 lượt 2 bị lỗi chữ. Giữ nguyên ngưỡng nghiệm thu theo plan.
- Kiểm cách ly với SQLite tạm, không nạp dotenv. 16 test liên quan đạt. Backend 4.161 đạt, 1 bỏ qua. Frontend qua typecheck, lint, 40 bộ test và build. Đã kiểm diff.
- Tổng số dòng thêm và xóa — 121 (+86 / −35).

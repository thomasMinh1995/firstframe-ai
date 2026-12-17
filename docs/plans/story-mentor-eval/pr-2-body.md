## Giữ đúng ý tác giả và hỏi đúng lúc ở bước Làm rõ

Closes #499 · Liên quan #96 · `fix/story-mentor-intent` → `dev`

- Chỉ sửa prompt Story Mentor và tài liệu. Phân biệt hai ý định loại trừ nhau, giới hạn thực hiện và lựa chọn sáng tạo còn mở. Giữ nguyên bộ ca, khóa chấm, model và cài đặt.
- X2 ở `53a12e2` đã đổi “biết chắc” thành “đoán được”. Sau sửa, cả ba lượt X2 đều giữ “không bao giờ biết” và “phải biết chắc tên thật”. Cả 12 lượt Vải đầu mùa giữ đúng lời mẹ và điểm kết đã chọn.
- Ba lượt × 20 ca trên `gemini-3.5-flash-lite` ở staging. So với dev, ASK từ 14/18 lên **18/18**, STOP từ 19/21 lên **21/21**, lượt vi phạm G1–G5 từ 9/60 xuống **0/60**. Bản sửa dừng ở cả 21 lượt FLEX, đúng quy ước của nhóm này. Câu hữu ích từ 26/38 thành 17/18. X1 lượt 2 tóm tắt thiếu một vế nhưng câu hỏi đủ hai vế. X1 lượt 3 lặp cả hai vế trước khi hỏi nên không tính là câu hữu ích.
- Nền `3b55e1061067fd890033137969199e9a36d5ac7f`. A `9b40c47917c2` giữ 60 phản hồi thật trước đó. B `1dfdcd529274` lấy 60 phản hồi mới, ghi riêng 3 lỗi 503 và đo bù các lượt thiếu. Codex đối chiếu theo khóa, chưa có người chấm độc lập.
- Kiểm cách ly với SQLite tạm, tắt dotenv. 39 test liên quan đạt. Backend `python -m pytest -q` có 4.161 đạt, 1 bỏ qua. Frontend qua `pnpm typecheck && pnpm lint && pnpm test && pnpm build` (40 bộ test). Đã chạy `git diff --check` và tính lại bằng `python -m scripts.story_mentor_eval score`.
- Tổng số dòng thêm và xóa — 138 (+101 / −37).

## Tách số lần thao tác khỏi số vật trong dàn cảnh

Refs #352 · `fix/anchor-repeated-attempts-to-the-same-object` → dev `c301fd28c94e1864e9a6aaa6577cbb3bbfe07c28` · Dự toán 437 dòng.

Phân biệt hai lần tác động lên một bộ phận với tác động lên hai bộ phận khác nhau. Khi phần mở đã duyệt khớp brief, tách hai lần thử và mốc dừng bằng dữ liệu có thứ tự. Giữ nguyên lần thử chung ở cảnh được giao. Kiểm từng cảnh trước khi giữ qua lần sửa. Không sửa câu trả lời để giả lập đúng mốc, không thêm yêu cầu mới.

- `python -B -m pytest -q tests/test_outline_attempt_anchors.py` · Đỏ 30/45 trên bản nền, gồm 23 lỗi hành vi và 7 ca thiếu hàm đối chiếu. Sau sửa đạt 45/45 và 306/306 bài liên quan.
- `python -B -m pytest -q` · Backend đạt 3.709 bài, bỏ qua 1 bài lịch sử. Checkout sạch, tắt dotenv, SQLite và dataset tạm.
- Phát lại ngoại tuyến hai ứng viên ở c301fd2. Ứng viên đầu bị loại ở cả hai cảnh, không giữ cảnh đổi kéo thành đẩy. Ứng viên sau vẫn bị chặn trước Writer vì đổi vật và thừa thao tác. Lần đầu và lần sửa có 7.139 và 9.238 byte dữ liệu đầu vào. Hai ứng viên cũ khác tới được bước kiểm độc lập, chưa khẳng định chất lượng đầu ra mới.
- `npm ci` và `pnpm typecheck && pnpm lint && pnpm test && pnpm build && git diff --check` đạt. Chrome với fixture ở 320 và 390 px đạt 50/50.
- `git diff --check origin/dev...HEAD` và `git diff --numstat origin/dev...HEAD` · 304 dòng thay đổi, thêm 301, xóa 3. Đối chiếu lại trên GitHub trước khi squash.
- Chờ nghiệm thu staging trước khi dùng `Closes #352`. Giữ Gemini không gắn billing.

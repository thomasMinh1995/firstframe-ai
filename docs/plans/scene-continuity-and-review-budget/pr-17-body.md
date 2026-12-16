## Gắn hành động giữ liên tục vào lúc khâu và tránh lặp thao tác chuẩn bị

Refs #297 · `fix/keep-continuous-support-through-the-stitch` → dev `605f435d14c5002acbcbfc59ac327cdfcfdb391d` · Dự toán 410 dòng.

Đặt phần giữ liên tục vào đúng lúc khâu và gắn việc người con giữ quai với lần kéo thử chung. Kiểm người, vật và ý tác giả. Chỉ bỏ phần chuẩn bị bị lặp trong dàn cảnh sinh mới khi có chứng cứ cho cùng hành động, cùng vật và cùng vị trí. Yêu cầu Writer viết phản ứng có đối tượng, bỏ động từ cụt và giữ nguyên điểm cắt.

- `python -B -m pytest -q tests/test_continuous_support.py` · Đỏ 67/121 trên nền dev. Sau sửa đạt 121/121 và 1.387/1.387 bài liên quan.
- `python -B -m pytest -q` · Backend đạt 4.064 bài, bỏ qua 1 bài lịch sử. Checkout sạch, tắt dotenv, SQLite và dataset tạm.
- Kiểm ngoại tuyến cb58c29. Mỗi phần thân có một lượt phối hợp trước kết quả. Mô phỏng không có lỗi từ bộ kiểm dàn cảnh, phát lại Writer có điều chỉnh vị trí cho hai thao tác đã lược trong cảnh hai của Cúc áo. Khớp 4/4 điểm cắt và toàn bộ thoại đã lưu. Chưa tính điểm sinh mới hoặc suy thời lượng từ ngân sách 150 giây.
- `npm ci` và `pnpm typecheck && pnpm lint && pnpm test && pnpm build && git diff --check` đạt. Chrome với fixture ở 320 và 390 px đạt 50/50.
- `git diff --check origin/dev...HEAD` và `git diff --numstat origin/dev...HEAD` · 410 dòng thay đổi, thêm 392, xóa 18. Đối chiếu lại trên GitHub trước khi squash.
- Chờ nghiệm thu staging trước khi dùng `Closes #297`. Giữ Gemini không gắn billing.

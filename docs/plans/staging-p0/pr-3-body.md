Closes #339

Chỉ backend staging nhận cấu hình Langfuse lúc chạy. Giữ chế độ local trên loopback. Xuất metadata theo danh sách cho phép, bỏ nội dung, lỗi thô và phản hồi model. Chưa thay provider hoặc cho phép toàn văn.

- Nhánh `feat/connect-staging-backend-to-langfuse` → `dev`, base `9a1e0abaef00a9bef2ec5152615eac8e5d08409f`. Tổng 476 dòng.
- Trước sửa, `python -m pytest -q tests/test_langfuse_export.py` có 5 lỗi trên dev. Staging nhận loopback nhưng bỏ qua HTTPS hợp lệ. Sau sửa 19/19 đạt. 42/42 với các suite liên quan. Kiểm cả 307, lỗi kết nối, checkpoint, tắt trace và mã đánh dấu trong trường bất thường. Sửa thêm việc loại nhầm số token hợp lệ, chỉ giữ số nguyên không âm trong bốn trường đã biết.
- Backend đầy đủ 1.102 đạt, bỏ qua 1 kiểm thử lịch sử. Ruff đạt. Dùng checkout sạch, SQLite tạm và tắt dotenv. Frontend đạt `pnpm typecheck && pnpm lint && pnpm test && pnpm build && git diff --check`.
- `bash deploy/staging/smoke.sh` đạt với dữ liệu giả. Image `bf48703f5b90c97e76d2205097f7765e70b7c2f2` gửi một trace QA tới Cloud Hobby Tokyo. HTTP 200. Đọc lại 4/4 bản ghi, đúng ID, staging, SHA. Không tìm thấy cả ba dấu thử ở payload OTLP hoặc trace đọc lại. Đã thu hồi khóa QA tạm.
- [Cách kiểm và tắt trace](https://github.com/thomasMinh1995/firstframe-ai/blob/feat/connect-staging-backend-to-langfuse/deploy/staging/README.md#trace-story-plan-từ-compose-339). Cấu hình staging đã sẵn sàng. Chỉ kiểm runtime VM sau khi PR được squash vào dev.
- Đối chiếu `git diff --check origin/dev...HEAD` và `git diff --numstat origin/dev...HEAD`.

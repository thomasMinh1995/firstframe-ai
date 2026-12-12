Closes #348

Cấp khóa Gemini qua SSH sau bước build. Chỉ backend staging nhận khóa lúc chạy. Mặc định `STAGING_AI_PROVIDER=disabled`. Project Gemini giữ billing tắt. Endpoint có xác thực `/api/ai/status` xác nhận cấu hình, không gọi model. `/health` độc lập.

- Nhánh `infra/configure-gemini-on-staging` → `dev`, base `fe12c711c0eb0a235c76b5dc0467f1e912c9cefb`. Tổng 393 dòng.
- Trước sửa, `python -m pytest -q tests/test_staging_gemini.py` có 10 lỗi trên dev về hạn mức, tiếp tục và trạng thái. Thêm phép thử triển khai phát hiện thiếu bộ lọc và Bash 3.2 bỏ qua đầu vào sai. Sau sửa đạt 13/13. Giữ kết quả đã nhận, chặn gửi lại khi lỗi hoặc quá giới hạn, kể cả khi tiếp tục nháp.
- Backend `python -m pytest -q -rs` đạt 1.156, bỏ qua một kiểm thử lịch sử như dev. Checkout cô lập, SQLite tạm, tắt dotenv. Frontend đạt `pnpm typecheck && pnpm lint && pnpm test && pnpm build && git diff --check` và 48/48 ca mobile ở 320/390 px.
- `bash deploy/staging/smoke.sh` đạt HTTPS, 401 trước đăng nhập, cấu hình bật rồi tắt và dữ liệu còn sau thay container. Mô phỏng hai lần cài bằng Docker cắt mạng, tệp 0600 và thư mục 0700. Không tìm thấy dấu thử trong image, gói phát hành, frontend hoặc log.
- TLS 1.3 cục bộ với SDK Langfuse, phản hồi Gemini giả và bộ nhận OTLP cô lập. Đối chiếu 19 quan sát với cùng ID và SHA. Một lần gửi, lần kế tiếp bị chặn, checkpoint còn, không lộ nội dung. Đã kiểm riêng trace QA trên VM ở dev, 4/4 quan sát. Không gọi thêm Gemini thật.
- Cấu hình thử 1 lần gửi, 1.024 token đầu ra, 180 giây. Chia hạn mức cho cả lượt nháp, hoặc cho một thao tác thủ công gồm các lần thử lại. Trước khi bật trên VM cần duyệt lượt API thật riêng và kiểm trace trên bản phát hành mới. Xem `deploy/staging/README.md` trong repo.

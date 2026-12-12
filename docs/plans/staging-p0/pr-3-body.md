Closes #339

Đưa SDK và cấu hình trace vào bản Docker Compose triển khai từ `dev`.

- Nhánh `feat/connect-staging-backend-to-langfuse` → `dev`. Dự toán 325 dòng.
- Kiểm `langfuse_export` · SDK thiếu trong image → kiểm đúng đích, SHA, lỗi exporter và tắt trace.
- SHA, RED/GREEN, bằng chứng, kiểm giao diện và tổng dòng thực tế sẽ được cập nhật trước khi mở PR.

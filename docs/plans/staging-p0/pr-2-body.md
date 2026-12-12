Closes #338

Chuẩn bị nơi nhận trace độc lập với Langfuse local đang dùng cho phát triển.

- Nhánh `infra/provision-staging-langfuse` → `dev`. Dự toán 140 dòng.
- Kiểm `langfuse_setup` · Chưa có project riêng → gửi và đọc lại trace QA qua HTTPS, xác nhận tách khóa và lưu trữ.
- SHA, RED/GREEN, bằng chứng, kiểm giao diện và tổng dòng thực tế sẽ được cập nhật trước khi mở PR.

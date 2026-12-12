Closes #348

Cho phép backend staging gọi Gemini có giới hạn, theo dõi được và có thể tắt khi cần.

- Nhánh `infra/configure-gemini-on-staging` → `dev`. Dự toán 295 dòng.
- Kiểm `staging_gemini` · Chưa cấp cấu hình → thử khả dụng riêng, bảo vệ khóa, hạn mức và tắt được.
- SHA, RED/GREEN, bằng chứng, kiểm giao diện và tổng dòng thực tế sẽ được cập nhật trước khi mở PR.

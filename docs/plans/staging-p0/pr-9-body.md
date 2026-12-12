Closes #345

Bổ sung kiểm thử hai tài khoản và diễn tập khôi phục sau lượt Google Login đã nghiệm thu với một tài khoản.

- Nhánh `qa/verify-staging-access-and-recovery` → `dev`. Dự toán 245 dòng.
- Kiểm `staging_recovery` · Kiểm hai tài khoản cách ly và phục hồi SQLite trong thư mục khác, không thay dữ liệu thật.
- SHA, RED/GREEN, bằng chứng, kiểm giao diện và tổng dòng thực tế sẽ được cập nhật trước khi mở PR.

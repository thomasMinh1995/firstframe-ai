## Tách báo cáo dọn staging khỏi thông báo khởi tạo SSH

Closes #441

Sửa lỗi sau #440 · [Kế hoạch](plan.md) · `fix/staging-cleanup-report` → `dev`. Không đổi chính sách dọn, quyền WIF hoặc lịch.

- Baseline `___` và ca tái hiện từ `test_cleanup_report.py`. Trước khi sửa ___, sau khi sửa ___.
- Kiểm tra thông báo SSH lần đầu, báo cáo đơn, SHA, yêu cầu, lỗi IAP và bảo vệ log ___.
- Kiểm thử cách ly, Compose trên runner, cổng frontend, actionlint, ShellCheck ___.
- Tổng thêm + xóa so với dev ___/499, tự kiểm diff ___.
- Cần xác nhận riêng khi merge và khi chạy với quyền staging. Kết quả kiểm thật và giới hạn ___.

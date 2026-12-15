## Tách báo cáo dọn staging khỏi thông báo khởi tạo SSH

Closes #441

Sửa lỗi sau #440 · [Kế hoạch](plan.md) · `fix/staging-cleanup-report` → `dev`. Không đổi chính sách dọn, quyền WIF hoặc lịch.

- Baseline `___` và ca tái hiện từ `test_cleanup_report.py`. Trước khi sửa ___, sau khi sửa ___.
- Kiểm tra thông báo SSH lần đầu, báo cáo đơn, SHA, yêu cầu, lỗi IAP và bảo vệ log ___.
- Kiểm thử cách ly, Compose trên runner, cổng frontend, actionlint, ShellCheck ___.
- Kiểm hồi quy sau review với cùng bộ test trên `8d469b7` và bản sửa ___. Xác minh lỗi về `blockers`, cấu trúc `resources`, lượt `quick` và `deferred`, bảo toàn trạng thái `blocked` ___.
- Tổng thêm + xóa so với dev ___/499, tự kiểm diff ___.
- Cần xác nhận riêng khi merge và khi chạy với quyền staging. Kết quả kiểm thật và giới hạn ___.

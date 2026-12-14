## Phân tích dev và main trước khi đồng bộ

Closes #433

Task 5/6 · `feat/main-sync-preview` → `dev` · Độc lập · [Kế hoạch đồng bộ](sync-main.md) · Dự toán 390 dòng.

Chỉ đọc lịch sử Git, diff, tag và bằng chứng staging. Hiển thị quyết định, tên phiên bản đề xuất và mốc phục hồi. Không có quyền ghi hoặc quyền truy cập VM.

- Baseline dev `___`. Chạy `python3 -m unittest discover -s tests/main_sync -p 'test_preview.py'`. RED khi thiếu quyết định theo hai chiều lịch sử ___ → GREEN ___.
- Kiểm bằng nhau, chỉ dev tiến, chỉ main tiến, phân kỳ, cây giống nhau, lịch sử thiếu, CI xanh nhưng bỏ qua deploy và đổi ngày giờ Việt Nam ___.
- Kiểm quyền, cô lập dữ liệu, cổng frontend, kiểm workflow, diff và numstat ___, tổng thêm + xóa ___/499.

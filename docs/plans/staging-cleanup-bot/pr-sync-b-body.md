## Đồng bộ có duyệt và tạo một tag cho mỗi phiên bản

Closes #434

Task 6/6 · `feat/main-sync-version` → `dev` · Sau #433 · [Kế hoạch đồng bộ](sync-main.md) · Dự toán 470 dòng.

Chốt SHA hai nhánh và tên tag. Chỉ ghi khi được duyệt đúng bộ giá trị. Yêu cầu cập nhật nguyên tử, kiểm lại remote và diễn tập khôi phục trên repo cách ly.

- Baseline dev `___`. Chạy `python3 -m unittest discover -s tests/main_sync -p 'test_publish.py'`. RED khi thiếu giao dịch đồng bộ kèm tag ___ → GREEN ___.
- Bằng chứng từ chối một ref, tag trùng, quyền thiếu, SHA đổi, hai lượt đồng thời, mất kết nối, chạy lặp, đọc lại bản sao đầu tiên và phục hồi tag cũ ___.
- Xác nhận Checks trên main, không deploy production, quyền tách khỏi cleanup, cổng frontend, kiểm workflow, diff và numstat ___, tổng thêm + xóa ___/499.

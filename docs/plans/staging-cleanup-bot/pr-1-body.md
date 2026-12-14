## Kiểm kê staging và xem trước danh sách dọn

Closes #429

Task 1/6 · `feat/staging-cleanup-inventory` → `dev` · Độc lập · [Kế hoạch](plan.md) · Dự toán 465 dòng.

Đo byte và inode, xác minh mount, liên kết release, SHA và container. Hiển thị mục được giữ, mục có thể dọn và lý do. Chỉ kiểm kê. Bổ sung bộ test Bot vào job Compose.

- Baseline dev `___`. Chạy `python3 -m unittest discover -s deploy/staging/tests -p 'test_inventory.py'`. RED ___ → GREEN ___.
- Fixture đầy ổ, thiếu inode, gói lớn, ngưỡng 80/90%, mất bản dự phòng, dry-run không đổi tài nguyên và log đã lọc ___.
- Cách ly môi trường, suite Bot, Compose smoke, cổng frontend và kiểm workflow ___.
- Diff check và numstat so với dev ___, tổng thêm + xóa ___/499. Dung lượng cần đối chiếu trước squash ___.

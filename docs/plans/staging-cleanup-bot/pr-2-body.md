## Thu hồi có chọn lọc image, gói SCP và release cũ

Closes #430

Task 2/6 · `feat/staging-cleanup-apply` → `dev` · Sau #429 · [Kế hoạch](plan.md) · Dự toán 455 dòng.

Xác minh lại từng mục dưới khóa, bảo vệ bản hiện hành, dự phòng, lượt đang chạy và các container. Chưa bật xóa tự động trên VM staging.

- Baseline dev `___`. Chạy `python3 -m unittest discover -s deploy/staging/tests -p 'test_apply.py'`. RED ___ → GREEN ___.
- Danh sách giữ và thu hồi trên dữ liệu giả, lượt hai, mốc 24 giờ, tệp đổi inode, mount, tag dùng chung, khóa bận, lỗi giữa chừng và kiểm không lộ secret ___.
- Cách ly môi trường và Docker, suite Bot, Compose smoke, cổng frontend ___.
- Diff check và numstat so với dev ___, tổng thêm + xóa ___/499. Dung lượng cần đối chiếu trước squash ___.

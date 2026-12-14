## Kiểm dung lượng trước SCP và xử lý sau deploy

Closes #431

Task 3/6 · `feat/staging-cleanup-deploy` → `dev` · Sau #430 · [Kế hoạch](plan.md) · Dự toán 480 dòng.

Tích hợp với Staging qua IAP. Giữ điều kiện CI và SHA, mặc định dry-run. Báo cáo riêng kết quả triển khai, rollback và dọn.

- Baseline dev `___`. Chạy `python3 -m unittest discover -s deploy/staging/tests -p 'test_deploy.py'`. RED ___ → GREEN ___.
- Bằng chứng mô phỏng đủ/thiếu chỗ, dev đổi SHA, upload dở, ngắt SSH, probe lỗi, rollback, dọn lỗi sau deploy thành công và chạy lại ___.
- Cách ly môi trường, suite Bot, Compose smoke, cổng frontend, kiểm shell và workflow ___.
- Diff check và numstat so với dev ___, tổng thêm + xóa ___/499. Cách đối chiếu SHA phục vụ sau squash và tắt Bot ___.

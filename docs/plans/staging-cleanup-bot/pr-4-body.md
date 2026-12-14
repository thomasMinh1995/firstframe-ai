## Lên lịch và chạy Cleanup Bot thủ công trên GitHub Actions

Closes #432

Task 4/6 · `feat/staging-cleanup-actions` → `dev` · Sau #431 · [Kế hoạch](plan.md) · Dự toán 425 dòng.

Thêm `staging-cleanup.yml` với `schedule` và `workflow_dispatch` chỉ trên nhánh mặc định `dev`. Kiểm đầy đủ lúc 03:00 giờ Việt Nam, đo nhanh lúc 09:00, 15:00 và 21:00. Lượt tay mặc định `dry-run`. Lịch mặc định tắt qua `FIRSTFRAME_CLEANUP_SCHEDULE_ENABLED`. Bot dùng khóa chung trên VM và hàng đợi riêng trên GitHub, chỉ truy cập staging qua IAP.

- Baseline dev `___`. Chạy `python3 -m unittest discover -s deploy/staging/tests -p 'test_actions.py'`. RED ___ → GREEN ___.
- Kết quả kiểm cron UTC, bù lịch, khóa bận, cờ tắt, quyền của lượt tay, chặn ref ngoài dev, SHA phục vụ và báo cáo Actions ___.
- Cách ly môi trường, suite Bot, Compose smoke, cổng frontend, actionlint cả hai workflow và kiểm phạm vi quyền ___.
- Diff check và numstat so với dev ___, tổng thêm + xóa ___/499. Cách ghi bằng chứng sau rollout và điều kiện dừng ___.

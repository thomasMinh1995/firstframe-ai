# Giữ tiếng của nháp khi tạm dừng hoặc tiếp tục

Closes #584

Giai đoạn 2 · [Công việc 32](giai-doan-2.md) · `fix/draft-run-writing-target` → `dev` · nền thực hiện `___` · sau PR 30, 31 · dự toán 435 dòng.

Lưu `target_language` khi tạo lượt, dùng cho bản tạm, từng cảnh, góp ý và tiếp tục. Khi nhận nháp, lấy đích đã lưu làm `writing_language` của phiên bản. Đưa phiên bản chính sách vào cấu hình tương thích. Giữ khoá phát lại và điều kiện chặn nhận nháp đã lỗi thời. Phạm vi chính gồm api/routes/draft_runs.py, application/draft_run_store.py, draft_workflow.py, draft_progress.py.

- Kiểm thử theo [quy ước](giai-doan-1.md) — P · test_draft_runs.py, test_draft_progress.py, test_provider_checkpoint_recovery.py, test_completed_critic_failures.py.
- **RED dự kiến** — Lượt auto đang chờ có thể đổi tiếng khi mở lại hoặc mất dấu đích trong bước viết.
- **GREEN cần đạt** — Đổi UI hay thiết lập của bản làm việc không đổi lượt đã tạo. Giữ được dữ liệu cũ khi cấu hình lệch, không phát lại lượt chưa rõ và không nhận nhầm nháp.
- [ ] Bằng chứng `___` · [kiểm tra chung](plan.md) `___` · thực tế `+___ / −___`, tổng ≤ 499 · tự rà soát và xác nhận CI trên SHA `___`.

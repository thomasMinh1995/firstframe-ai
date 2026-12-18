# Trạng thái tạo nháp và khôi phục

Closes #___

Giai đoạn 1 · [Công việc 20](giai-doan-1.md) · `feat/bilingual-draft-status` → `dev` · nền thực hiện `___` · sau PR 03–05, 08 · dự toán 455 dòng.

Dịch bằng mã bước và lý do tiếp tục. Trả mã cho review_error, chặn cấu hình, chưa rõ lần gửi, 429/503, active_draft_run. Không đổi đối tượng run lưu hoặc lần gửi AI. Phạm vi chính gồm draftRunsApi.ts, draftRunPolling.ts, draftWorkflowState.ts, DraftWorkflow.tsx, api/routes/draft_runs.py.

- Kiểm thử theo [quy ước](giai-doan-1.md) — F · draft-workflow.cjs, draft-run-start.cjs, P · test_draft_progress.py, test_draft_runs.py.
- **RED dự kiến** — Đổi tiếng lúc polling làm mất bước hoặc hiện lỗi thô của backend.
- **GREEN cần đạt** — Mọi trạng thái có nhãn, phát hiện đúng lượt đang chạy, giữ lịch kiểm tra, không gửi trùng và không hiển thị dữ liệu nội bộ.
- [ ] Bằng chứng `___` · [kiểm tra chung](plan.md) `___` · thực tế `+___ / −___`, tổng ≤ 499 · tự rà soát và xác nhận CI trên SHA `___`.

# Khôi phục an toàn khi đầu ra sai tiếng

Closes #594

Giai đoạn 2 · [Công việc 42](giai-doan-2.md) · `fix/writing-language-recovery` → `dev` · nền thực hiện `___` · sau PR 32–41 · dự toán 420 dòng.

Xử lý `generated_language_mismatch` trong HTTP, NDJSON và nháp tự động. Kiểm trước khi nhận đề xuất và hiển thị lý do theo tiếng giao diện. Chỉ cho thử lại bước phù hợp khi đã rõ trạng thái. Bổ sung số liệu tổng hợp phân biệt sai tiếng, thiếu bằng chứng, lỗi cấu trúc, nhà cung cấp và lượt bị dừng. Phạm vi chính gồm api/routes/projects.py, draft_runs.py, application/draft_workflow.py, Workspace.tsx, DraftRunPanel.tsx, workflow_tracing.py.

- Kiểm thử theo [quy ước](giai-doan-1.md) — P · test_plan_recovery.py, test_draft_unavailable.py, test_workflow_trace.py, test_completed_critic_failures.py, B · writing-language.browser.cjs.
- **RED dự kiến** — Lần gọi sai tiếng hoặc lỗi sau checkpoint hiển thị thành công, mất bản trước hoặc tự gửi lại.
- **GREEN cần đạt** — Lượt bị chặn giữ bản nền, người dùng thấy bước nào chưa hoàn tất và hành động an toàn. Sự kiện tới muộn không kích hoạt nhận bản. Không ghi lời thoại vào số liệu mới.
- [ ] Bằng chứng `___` · [kiểm tra chung](plan.md) `___` · thực tế `+___ / −___`, tổng ≤ 499 · tự rà soát và xác nhận CI trên SHA `___`.

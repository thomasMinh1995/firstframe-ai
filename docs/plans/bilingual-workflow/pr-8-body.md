# Điều hướng và quản lý dự án

Closes #___

Giai đoạn 1 · [Công việc 08](giai-doan-1.md) · `feat/bilingual-workspace-navigation` → `dev` · nền thực hiện `___` · sau PR 02, 04, 05, 07 · dự toán 465 dòng.

Dịch thanh đầu, chọn dự án, trạng thái lưu, menu sáu bước, phím tắt và trạng thái chưa có dự án. Dùng ID bước cho điều hướng. Tách nhãn mặc định khỏi tên thật tác giả đặt. Phạm vi chính gồm Workspace.tsx, WorkspaceStage.tsx, WorkspaceTools.tsx, workspaceToolState.ts, projectNavigation.css.

- Kiểm thử theo [quy ước](giai-doan-1.md) — F · workspace-tools.cjs, B · mobile-workspace-project-context.browser.cjs, ui-language.browser.cjs.
- **RED dự kiến** — Chuyển tiếng trong menu làm nhãn bước, tiêu đề và nút tiếp theo không nhất quán.
- **GREEN cần đạt** — Giữ project, lịch sử URL, bước, vùng đang cuộn, nút mở và nội dung. Tên dài không che nút, dùng được với local và Google.
- [ ] Bằng chứng `___` · [kiểm tra chung](plan.md) `___` · thực tế `+___ / −___`, tổng ≤ 499 · tự rà soát và xác nhận CI trên SHA `___`.

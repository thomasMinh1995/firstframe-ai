# Điều hướng và quản lý dự án

Closes #534

Giai đoạn 1 · [Công việc 08](giai-doan-1.md) · `feat/bilingual-workspace-navigation` → `dev` · nền thực hiện `6062311fa1e307838f73acdeb19e45a4fe12a16f` · sau PR 02, 04, 05, 07 · dự toán 465 dòng.

Dịch thanh đầu, chọn dự án, trạng thái lưu, menu sáu bước, phím tắt và trạng thái chưa có dự án. Dùng ID bước cho điều hướng. Tách nhãn mặc định khỏi tên thật tác giả đặt. Phạm vi chính gồm Workspace.tsx, WorkspaceStage.tsx, WorkspaceTools.tsx, workspaceToolState.ts, projectNavigation.css.

- Kiểm thử theo [quy ước](giai-doan-1.md) — F · workspace-tools.cjs, B · mobile-workspace-project-context.browser.cjs, ui-language.browser.cjs.
- **RED dự kiến** — Chuyển tiếng trong menu làm nhãn bước, tiêu đề và nút tiếp theo không nhất quán.
- **GREEN cần đạt** — Giữ project, lịch sử URL, bước, vùng đang cuộn, nút mở và nội dung. Tên dài không che nút, dùng được với local và Google.
- [x] RED trên bản giao diện Anh vẫn có nút Dự án mới. GREEN dùng nhãn New project, 6 bước có cùng ID, tiêu đề người viết đặt “Lưu thay đổi” không bị dịch. Kiểm workspace-tools.cjs và thao tác chuyển tiếng ở ba kích thước.
- [x] Đã chạy `pnpm typecheck && pnpm lint && pnpm test && pnpm build && git diff --check` trong worktree cách ly, không nạp .env. Chrome kiểm tra bộ chọn bằng bàn phím ở 320, 390, 1440 px. Tổng +273 / −97. Xem SHA và kiểm tra CI tại PR.

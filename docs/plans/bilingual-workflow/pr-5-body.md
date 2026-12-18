# Tách tiến trình khỏi tiếng sáng tác

Closes #528

Giai đoạn 1 · [Công việc 05](giai-doan-1.md) · `fix/ui-language-progress` → `dev` · nền thực hiện `b0dfad0e0690242b444d1d2681348e2a584b5c23` · sau PR 02–04 · dự toán 385 dòng.

Thay mọi đường lấy tiếng hiển thị từ response_language, kể cả chữ lỗi khi mất kết nối và nhánh xem khung đang tạo. Lưu stage, status và số lần lặp, dịch khi hiển thị. Phạm vi chính gồm Workspace.tsx, WorkspaceTools.tsx, OperationProgress.tsx, progressState.ts, projectsApi.ts.

- Kiểm thử theo [quy ước](giai-doan-1.md) — F · progress.cjs, streaming-checkpoint.cjs, B · process-timeline.browser.cjs.
- **RED dự kiến** — Giao diện Anh với sáng tác VI hoặc auto hiện tiến trình Việt. Giao diện Việt với sáng tác EN hiện tiến trình Anh.
- **GREEN cần đạt** — Bảy nhóm thao tác, mốc khung truyện tạm, lỗi, gián đoạn và lượt lặp đổi tiếng tại chỗ. Số POST, thứ tự, đồng hồ và ID giữ nguyên.
- [x] RED đổi giao diện Anh giữa lượt Làm rõ vẫn hiện Tiến trình xử lý. GREEN trong Chrome ở 320, 390 và 1440 px, chỉ một POST, không tạo lại phần tử tiến trình, tiêu đề đổi ngay cả khi chưa trả kết quả và khi đã hoàn tất.
- [x] Đã chạy `pnpm typecheck && pnpm lint && pnpm test && pnpm build && git diff --check` trong worktree cách ly, không nạp .env. Chrome kiểm tra bộ chọn bằng bàn phím ở 320, 390, 1440 px. Tổng +53 / −23. Xem SHA và kiểm tra CI tại PR.

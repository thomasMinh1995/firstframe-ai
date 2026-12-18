# Tách tiến trình khỏi tiếng sáng tác

Closes #___

Giai đoạn 1 · [Công việc 05](giai-doan-1.md) · `fix/ui-language-progress` → `dev` · nền thực hiện `___` · sau PR 02–04 · dự toán 385 dòng.

Thay mọi đường lấy tiếng hiển thị từ response_language, kể cả chữ lỗi khi mất kết nối và nhánh xem khung đang tạo. Lưu stage, status và số lần lặp, dịch khi hiển thị. Phạm vi chính gồm Workspace.tsx, WorkspaceTools.tsx, OperationProgress.tsx, progressState.ts, projectsApi.ts.

- Kiểm thử theo [quy ước](giai-doan-1.md) — F · progress.cjs, streaming-checkpoint.cjs, B · process-timeline.browser.cjs.
- **RED dự kiến** — Giao diện Anh với sáng tác VI hoặc auto hiện tiến trình Việt. Giao diện Việt với sáng tác EN hiện tiến trình Anh.
- **GREEN cần đạt** — Bảy nhóm thao tác, mốc khung truyện tạm, lỗi, gián đoạn và lượt lặp đổi tiếng tại chỗ. Số POST, thứ tự, đồng hồ và ID giữ nguyên.
- [ ] Bằng chứng `___` · [kiểm tra chung](plan.md) `___` · thực tế `+___ / −___`, tổng ≤ 499 · tự rà soát và xác nhận CI trên SHA `___`.

# Đọc và sửa bản nháp tự động

Closes #563

Giai đoạn 1 · [Công việc 21](giai-doan-1.md) · `feat/bilingual-draft-reader` → `dev` · nền thực hiện `37e735a994cdab3480347d67216b8a464961dd42` · sau PR 16, 18, 20 · dự toán 445 dòng.

Dịch bộ chọn lượt, chỉ dẫn bước, nội dung cần xem, trạng thái lưu nháp, huỷ, nhận bản và cảnh báo thay thế. Lưu mã thông báo chưa kết xuất. Phân biệt bản AI và bản tác giả. Phạm vi chính gồm DraftRunPanel.tsx, draftWorkflowActions.ts, candidateAutosave.ts, Workspace.tsx.

- Kiểm thử theo [quy ước](giai-doan-1.md) — F · candidate-autosave.cjs, draft-workflow-actions.cjs, B · draft-reader-content-first.browser.cjs.
- **RED dự kiến** — Đổi UI làm mất bản đang sửa trong nháp hoặc trạng thái nhận và lưu lẫn tiếng.
- **GREEN cần đạt** — Giữ candidate_revision, bước đang xem, thông báo lỗi và nguồn. Chỉ thay bản đang viết sau xác nhận.
- [x] RED khi nhận sai revision chưa có mã candidate_changed. GREEN các bộ `draft-workflow-actions`, `draft-workflow`, `draft-follow-reader`, `draft-parent-steps`, `draft-workflow-transitions` xác minh phục hồi, không gửi POST lại, nguồn cũ và quyền sửa.
- [x] Đã chạy `pnpm typecheck && pnpm lint && pnpm test && pnpm build && git diff --check` trong worktree cách ly, không nạp .env. Chrome kiểm tra bộ chọn bằng bàn phím ở 320, 390, 1440 px. `pnpm test:browser:screenplay-mobile` qua với SQLite tạm và provider giả, đổi cổng thử thành 3167/8167. Tổng +196 / −80. Xem SHA và kiểm tra CI tại PR.

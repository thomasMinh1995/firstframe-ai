# Đọc và sửa bản nháp tự động

Closes #___

Giai đoạn 1 · [Công việc 21](giai-doan-1.md) · `feat/bilingual-draft-reader` → `dev` · nền thực hiện `___` · sau PR 16, 18, 20 · dự toán 445 dòng.

Dịch bộ chọn lượt, chỉ dẫn bước, nội dung cần xem, trạng thái lưu nháp, huỷ, nhận bản và cảnh báo thay thế. Lưu mã thông báo chưa kết xuất. Phân biệt bản AI và bản tác giả. Phạm vi chính gồm DraftRunPanel.tsx, draftWorkflowActions.ts, candidateAutosave.ts, Workspace.tsx.

- Kiểm thử theo [quy ước](giai-doan-1.md) — F · candidate-autosave.cjs, draft-workflow-actions.cjs, B · draft-reader-content-first.browser.cjs.
- **RED dự kiến** — Đổi UI làm mất bản đang sửa trong nháp hoặc trạng thái nhận và lưu lẫn tiếng.
- **GREEN cần đạt** — Giữ candidate_revision, bước đang xem, thông báo lỗi và nguồn. Chỉ thay bản đang viết sau xác nhận.
- [ ] Bằng chứng `___` · [kiểm tra chung](plan.md) `___` · thực tế `+___ / −___`, tổng ≤ 499 · tự rà soát và xác nhận CI trên SHA `___`.

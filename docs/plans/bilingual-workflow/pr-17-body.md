# Xem trước và nhận phương án sửa

Closes #___

Giai đoạn 1 · [Công việc 17](giai-doan-1.md) · `feat/bilingual-screenplay-proposals` → `dev` · nền thực hiện `___` · sau PR 16 · dự toán 390 dòng.

Dịch phạm vi sửa, trước và sau, quay lại, nhận và lưu, lỗi phiên bản, phản hồi đến muộn. Giữ phạm vi sửa thoại và các mã từ chối của API. Phạm vi chính gồm ScreenplayProposals.tsx, ScreenplayRevisionScope.tsx, Workspace.tsx, api/routes/screenplays.py.

- Kiểm thử theo [quy ước](giai-doan-1.md) — B · screenplay-writing.browser.cjs, dialogue-revision.browser.cjs, P · test_screenplay_revisions.py.
- **RED dự kiến** — Sau khi chuyển tiếng, bản xem trước không rõ đang sửa khối nào hoặc nhãn xác nhận sai.
- **GREEN cần đạt** — Không đổi scene_id, block_ids, người nói hay phạm vi. Quay lại giữ nguyên, nguồn đổi phải xem lại, chỉ nhận khi tác giả xác nhận.
- [ ] Bằng chứng `___` · [kiểm tra chung](plan.md) `___` · thực tế `+___ / −___`, tổng ≤ 499 · tự rà soát và xác nhận CI trên SHA `___`.

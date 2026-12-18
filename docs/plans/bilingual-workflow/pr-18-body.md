# Góp ý cảnh và quay về nguồn

Closes #___

Giai đoạn 1 · [Công việc 18](giai-doan-1.md) · `feat/bilingual-screenplay-sources` → `dev` · nền thực hiện `___` · sau PR 13, 16, 17 · dự toán 455 dòng.

Dịch nhãn nguồn, tác động, quyền tác giả và vùng cần đối chiếu, dùng ID thay cho thay thế chuỗi. Giữ nguyên lời nhận xét, gợi ý và trích dẫn trong bản đã lưu. Phạm vi chính gồm ScreenplayFeedback.tsx, screenplaySourceNavigation.ts, SourceComparison.tsx, sourceChanges.ts, provenance.ts.

- Kiểm thử theo [quy ước](giai-doan-1.md) — F · source-changes.cjs, B · screenplay-feedback.browser.cjs, screenplay-context.browser.cjs.
- **RED dự kiến** — Đổi UI làm mất liên kết tới lựa chọn tác giả hoặc hiển thị sai nhãn nguồn.
- **GREEN cần đạt** — Đi và về đúng cảnh, chọn đúng đoạn kể cả ký tự có dấu, không hiện nhãn cũ như phần lời góp ý, giữ lịch sử.
- [ ] Bằng chứng `___` · [kiểm tra chung](plan.md) `___` · thực tế `+___ / −___`, tổng ≤ 499 · tự rà soát và xác nhận CI trên SHA `___`.

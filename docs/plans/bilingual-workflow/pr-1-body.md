# Chốt cách tách hai ngôn ngữ

Closes #519

Giai đoạn 1 · [Công việc 01](giai-doan-1.md) · `docs/bilingual-workflow` → `dev` · nền thực hiện `e4187829c2fea9c6d5f6162dd32c66195cb7ef18` · không có phụ thuộc · dự toán 498 dòng.

Chốt phạm vi, tên nút, hai giá trị mặc định, hành vi đổi tiếng, tương thích và điều kiện nghiệm thu. Tham chiếu giai đoạn 2 bằng tên tệp cho tới khi PR 28 đưa tài liệu đó vào Git. Phạm vi chính gồm plan.md, giai-doan-1.md, mẫu 01–27.

- Đối chiếu tài liệu — Kiểm liên kết Markdown, bảng phụ thuộc và tổng dòng Git của đúng nhóm tài liệu.
- RED/GREEN không áp dụng. Điều kiện đạt — Mỗi lựa chọn có nơi lưu riêng và không thể ghi đè lựa chọn kia. Mọi PR giao diện có mẫu, ca kiểm và dự toán riêng.
- [x] Đã đối chiếu liên kết, nhánh, phụ thuộc, phạm vi và dòng thay đổi. Chạy `pnpm typecheck && pnpm lint && pnpm test && pnpm build && git diff --check` trong worktree cách ly. 41 bộ kiểm đạt. Tổng +497 / −0. Theo dõi SHA và CI tại PR.

# Đăng nhập và khôi phục phiên

Closes #___

Giai đoạn 1 · [Công việc 07](giai-doan-1.md) · `feat/bilingual-account` → `dev` · nền thực hiện `___` · sau PR 02–04 · dự toán 345 dòng.

Dịch màn chờ, thiếu cấu hình, popup bị chặn, tài khoản, đăng xuất và xác nhận lại. Giữ quyền quản trị, abort theo UID và lối vào local. Chỉ dịch nội dung do Firstframe hiển thị. Phạm vi chính gồm AuthGate.tsx, authRequest.ts, googleAuth.ts, api/auth.py.

- Kiểm thử theo [quy ước](giai-doan-1.md) — F · authentication.cjs, B · authentication.browser.cjs, P · test_authentication.py.
- **RED dự kiến** — Trong lúc phiên hết hạn, đổi tiếng làm biến mất hướng dẫn hoặc để nguyên lỗi Việt.
- **GREEN cần đạt** — Không thay phiên, UID hoặc số lần đăng nhập. Sau khi xác nhận lại vẫn đúng dự án và bản sửa. Đổi tài khoản vẫn cô lập dữ liệu.
- [ ] Bằng chứng `___` · [kiểm tra chung](plan.md) `___` · thực tế `+___ / −___`, tổng ≤ 499 · tự rà soát và xác nhận CI trên SHA `___`.

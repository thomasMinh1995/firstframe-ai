# Đăng nhập và khôi phục phiên

Closes #532

Giai đoạn 1 · [Công việc 07](giai-doan-1.md) · `feat/bilingual-account` → `dev` · nền thực hiện `f2e6b0ace8e4128e02869d70fce271c78731aeb8` · sau PR 02–04 · dự toán 345 dòng.

Dịch màn chờ, thiếu cấu hình, popup bị chặn, tài khoản, đăng xuất và xác nhận lại. Giữ quyền quản trị, abort theo UID và lối vào local. Chỉ dịch nội dung do Firstframe hiển thị. Phạm vi chính gồm AuthGate.tsx, authRequest.ts, googleAuth.ts, api/auth.py.

- Kiểm thử theo [quy ước](giai-doan-1.md) — F · authentication.cjs, B · authentication.browser.cjs, P · test_authentication.py.
- **RED dự kiến** — Trong lúc phiên hết hạn, đổi tiếng làm biến mất hướng dẫn hoặc để nguyên lỗi Việt.
- **GREEN cần đạt** — Không thay phiên, UID hoặc số lần đăng nhập. Sau khi xác nhận lại vẫn đúng dự án và bản sửa. Đổi tài khoản vẫn cô lập dữ liệu.
- [x] RED khi chuyển sang English sau đăng nhập thất bại vẫn hiện tiếng Việt. GREEN Chrome 320, 390 px với Google SDK mô phỏng. Đổi giao diện khi chờ, huỷ hoặc chặn cửa sổ, thử lại, quay về trang chủ. Kiểm cả authentication.cjs và bộ xác thực API.
- [x] Đã chạy `pnpm typecheck && pnpm lint && pnpm test && pnpm build && git diff --check` trong worktree cách ly, không nạp .env. Chrome kiểm tra bộ chọn bằng bàn phím ở 320, 390, 1440 px. Tổng +64 / −22. Xem SHA và kiểm tra CI tại PR.

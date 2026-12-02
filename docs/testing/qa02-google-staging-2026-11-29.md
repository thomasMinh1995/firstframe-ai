# QA-02 — Đăng nhập Google thật trên staging

Nền `dev` tại `5b086a4bd65c577b491f1931eaee19bf99dc2cbb`.
Nhánh `codex/ff-sb-16a-google-staging`. Xem
[kết quả QA-02 kỹ thuật qua PR #151](qa02-technical-rehearsal-2026-11-29.md).

**Bị chặn ở bước chuẩn bị staging.** GitHub trả danh sách rỗng cho
environments và deployments. Cần URL frontend/API staging, SHA của
hai deploy, xác nhận Firebase staging và volume SQLite riêng, cùng
một tài khoản Google thử thường. Chưa có request tới staging.

| Bước kiểm trên staging | Kết quả |
| --- | --- |
| SHA deploy, Firebase staging, ADC và SQLite riêng | Chưa xác minh |
| GET không có `Authorization` tới `/api/auth/me` trả 401 | Chưa chạy |
| Popup Google thật và request từ UI trả 200 đúng tài khoản thử | Chưa chạy |
| Lưu rồi mở lại dự án hư cấu | Chưa chạy |
| Đăng xuất rồi reload về màn đăng nhập | Chưa chạy |

Checkout QA tạo mới từ `dev`, không có DB dự án sẵn và không có
file `.env` có thể tự nạp. Các test backend dùng SQLite tạm của
fixture và `PYTHON_DOTENV_DISABLED=1`. Backend có 960 test đạt, 1
skip. Frontend qua typecheck, lint, 30 bộ test và build.

Khi staging được xác nhận, chạy các bước trên cùng một deploy và
một tài khoản. Chỉ ghi trạng thái, SHA, origin và bằng chứng đã
lược thông tin định danh hoặc thông tin xác thực.

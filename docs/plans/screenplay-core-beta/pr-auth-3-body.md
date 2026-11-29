# Auth 3 — Xác thực Google và phân quyền backend

- Nhánh `feat/ha01-backend-auth` vào `dev`, squash merge. Tổng diff ___ dòng.
- RED tại `dev` ___
- GREEN và backend regression ___
- Typecheck, lint, test, build và diff check ___
- Đăng nhập Google thật ___

Google mode là mặc định ở backend. Cấu hình `FIREBASE_PROJECT_ID`, Firebase
Admin ADC và `CORS_ORIGINS` cho môi trường thử trước khi bật cùng frontend
`NEXT_PUBLIC_AUTH_MODE=google`. `ADMIN_UIDS` cấp quyền dữ liệu nội bộ.
UID từ token đã xác thực quyết định danh sách và quyền trên từng dự án.
Dự án legacy chưa gán owner nằm ngoài tài khoản Google cho đến khi người
vận hành gán rõ ràng theo Auth 1.

Test dùng tài khoản và provider giả, SQLite tạm và dotenv tắt. Bài tích
hợp Postgres local thuộc PG 1.

Closes #___

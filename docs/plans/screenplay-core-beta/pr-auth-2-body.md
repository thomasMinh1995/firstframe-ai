# Auth 2 — Đăng nhập và quản lý phiên frontend

- Nhánh `feat/ha01-frontend-auth` vào `dev`, squash merge. Tổng diff ___ dòng.
- RED tại `dev` ___
- GREEN cùng test, typecheck/lint/test/build/diff check ___
- Browser Google với Firebase/API giả ___

Build Google bật bằng `NEXT_PUBLIC_AUTH_MODE=google` cùng `NEXT_PUBLIC_API_BASE_URL`
và `NEXT_PUBLIC_FIREBASE_API_KEY`, `NEXT_PUBLIC_FIREBASE_AUTH_DOMAIN`,
`NEXT_PUBLIC_FIREBASE_PROJECT_ID`, `NEXT_PUBLIC_FIREBASE_APP_ID`. Transport xác thực
chỉ dùng URL thuộc API đã cấu hình. Ảnh tải qua Bearer và giải phóng Blob URL khi
rời ảnh hoặc đổi tài khoản. Đăng nhập lại giữ giao diện đang viết với cùng UID.

Bật cấu hình Google cùng Auth 3 vì `/api/auth/me` và kiểm quyền server thuộc
PR đó. Trước khi bật, build hiện tại tiếp tục chạy với cấu hình hiện có.
App/Auth tải từ CDN Firebase với phiên bản cố định. Browser sử dụng tài khoản
giả, luồng Google thật chờ backend và cấu hình thử. DB và `.env` thật ở ngoài đợt kiểm.

Closes #___

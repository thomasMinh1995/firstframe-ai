# Phát hành Google Login

Dùng bản build có lớp xác thực của `dev`. Kiểm tra staging bằng dữ liệu thử và hai tài khoản Google riêng trước khi mở quyền truy cập cho người dùng beta.

## Cấu hình staging

- Bật nhà cung cấp Google trong Firebase Authentication. Thêm tên miền frontend staging vào Authorized domains và lấy cấu hình Firebase Web App của cùng dự án. [Hướng dẫn Google Sign-In](https://firebase.google.com/docs/auth/web/google-signin)
- Frontend và URL API dùng HTTPS. Nếu API nằm sau reverse proxy, dùng đúng URL mà trình duyệt truy cập. Ví dụ, với API ở `https://api.staging.example/backend/api/projects`, URL cơ sở là `https://api.staging.example/backend`.
- Đặt các biến sau trước khi build frontend.

```dotenv
NEXT_PUBLIC_AUTH_MODE=google
NEXT_PUBLIC_API_BASE_URL=https://api.staging.example
NEXT_PUBLIC_FIREBASE_API_KEY=<web-api-key>
NEXT_PUBLIC_FIREBASE_AUTH_DOMAIN=<firebase-auth-domain>
NEXT_PUBLIC_FIREBASE_PROJECT_ID=<firebase-project-id>
NEXT_PUBLIC_FIREBASE_APP_ID=<firebase-app-id>
```

- Đặt `AUTH_MODE=google` và `FIREBASE_PROJECT_ID` ở backend. Dùng cùng Firebase project ID với frontend. Đặt `CORS_ORIGINS` thành các origin frontend được phép, phân cách bằng dấu phẩy. Để trống `ADMIN_UIDS` nếu chưa cần quản trị dataset và demo.
- Cấp Application Default Credentials cho tiến trình backend để xác thực token và kiểm tra thu hồi. Giữ thông tin xác thực Admin ở phía server. Nếu dùng tệp khóa, đặt tệp bên ngoài checkout và trỏ `GOOGLE_APPLICATION_CREDENTIALS` tới tệp đó. Dùng Firebase thật trên staging và bỏ biến `FIREBASE_AUTH_EMULATOR_HOST`. [Hướng dẫn Firebase Admin](https://firebase.google.com/docs/admin/setup)

## Dự án SQLite cũ

Sao lưu SQLite trước khi nâng bản triển khai. Dự án cũ chưa có chủ sẽ chưa xuất hiện trong thư viện Google. Đối chiếu đúng mã dự án với Firebase UID của tác giả. Dừng ghi vào cơ sở dữ liệu khi chạy lệnh gán chủ từ thư mục `backend`.

```sh
python -m app.application.project_ownership \
  --database /path/to/projects.sqlite3 \
  --project PROJECT_ID \
  --uid FIREBASE_UID
```

Chạy trên bản sao staging trước. Xác minh chủ mới mở được dự án, nội dung và revision vẫn đúng, rồi ghi lại kết quả gán. Dùng đường dẫn và UID từ môi trường đã xác minh khi thao tác trên dữ liệu thật.

## Kiểm tra trước khi mở beta

| Kiểm tra | Kỳ vọng |
| --- | --- |
| Gọi API dự án khi chưa đăng nhập | Trả `401`. `/health` trả `200`. |
| Tài khoản A tạo và mở lại dự án thử | Bản nháp đã lưu xuất hiện sau khi tải lại. Tải PDF của bản đã chọn thành công. |
| Tài khoản B mở thư viện | Chỉ hiện dự án của B. Backend trả `404` khi kiểm tra quyền trên dự án thử của A, kể cả khi phục vụ dưới tiền tố URL. |
| Tài khoản thường mở dataset hoặc demo nội bộ | Backend trả `403`. Tài khoản có UID được cấp quyền mở được công cụ nội bộ. |
| Đổi từ A sang B | Giao diện mở phiên của B. Yêu cầu đang chạy từ phiên A được hủy ở frontend. |

Lưu SHA bản triển khai, URL staging, kết quả từng ca và bản sao lưu SQLite đã kiểm tra. Mở beta sau khi các ca qua và bản build chứa bản vá SEC-01.

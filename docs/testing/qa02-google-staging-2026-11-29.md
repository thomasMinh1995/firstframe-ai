# QA-02 — Đăng nhập Google thật trên staging

**Đạt ngày 12/12/2026** trên [FirstFrame staging](https://firstframe-staging.34.124.205.130.nip.io/workspace)
với một tài khoản Google thường và dự án hư cấu. Frontend và API
dùng cùng origin HTTPS và cùng commit
[`58ac8c977a3af6c0d07ce8f53141b66726061109`](https://github.com/thomasMinh1995/firstframe-ai/commit/58ac8c977a3af6c0d07ce8f53141b66726061109).

## Bản triển khai

- [Staging, lần 2](https://github.com/thomasMinh1995/firstframe-ai/actions/runs/48932041082/attempts/2)
  đã qua Compose và deploy. Đã đối chiếu nhãn revision trên cả hai container.
- Backend dùng ADC của VM và quyền `firebaseauth.users.get` trên dự án
  Firebase Auth. Google provider đã bật và Firebase đã cho phép hostname staging.
- `/srv/firstframe-staging/data` là mount ext4 của Persistent Disk riêng.
  Thư mục `backend` trên đĩa này được gắn vào `/app/backend/.data`.
  Đã xác nhận tệp `projects.sqlite3` tại đó.

## Kết quả kiểm trực tiếp

| Bước | Kết quả |
| --- | --- |
| Trước đăng nhập | HTTP chuyển sang HTTPS với 308. TLS hợp lệ. Trang chủ và `/health` trả 200, `/api/auth/me` trả 401. |
| Google Login | Chọn tài khoản qua popup từ Workspace. Giao diện hiển thị đúng tài khoản. Log backend ghi `GET /api/auth/me` và `GET /api/projects` đều trả 200. Danh sách admin trống. |
| Lưu | Tạo dự án hư cấu và đợi trạng thái Đã lưu. API tạo trả 201 và cập nhật trả 200. |
| Mở lại | Tạo lại riêng container backend trên cùng SHA. ID container đã đổi. SQLite `quick_check` trả `ok` cả trước và sau. Tải lại thư viện và mở đúng ID dự án, API trả 200. Tên dự án, chất liệu, điểm dừng và thời lượng 150 giây khớp. |
| Đăng xuất | Tải lại URL dự án quay về màn đăng nhập và ẩn nội dung. Gọi API tài khoản, danh sách và chi tiết dự án khi thiếu phiên đều trả 401. |

## Lỗi phát hiện trong lần thử đầu

Sau popup, `/api/auth/me` trả 503. Phép tra cứu bằng Firebase Admin
trong container trả 403 do Identity Toolkit API chưa bật trên dự án
của tài khoản dịch vụ VM. Đã bật `identitytoolkit.googleapis.com`
trên dự án Compute Engine, đợi thay đổi có hiệu lực rồi kiểm lại ADC.
Đăng xuất, mở lại popup và chạy trọn quy trình ở bảng trên thành công
trên cùng bản build.

Lượt này kiểm một tài khoản. Xem thêm
[diễn tập quyền truy cập với fixture](qa02-technical-rehearsal-2026-11-29.md).

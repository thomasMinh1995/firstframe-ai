Closes #339

Cài SDK Langfuse trong image backend triển khai từ `dev`. Cấu hình kết nối qua Docker Compose để có thể đổi máy chủ mà không sửa luồng tạo kịch bản.

- Nhánh `feat/connect-staging-backend-to-langfuse` → `dev`. Base `9a1e0abaef00a9bef2ec5152615eac8e5d08409f` sau #337, #338. Dự toán 475 dòng.
- Kiểm `langfuse_export` · SDK thiếu trong image → xác nhận HTTPS, lọc dữ liệu, đúng ID và SHA, chịu được lỗi exporter.
- SHA, RED/GREEN, bằng chứng, kiểm giao diện và tổng dòng thực tế sẽ được cập nhật trước khi mở PR.

## Tiêu chí nghiệm thu
- [ ] Đọc `LANGFUSE_BASE_URL` từ biến môi trường lúc chạy. Staging chỉ gửi tới đúng đích HTTPS đã cấu hình, local chỉ dùng loopback. Chỉ cấp khóa cho backend. Kiểm kết nối trong Compose mà không cần thông tin riêng của nhà cung cấp VM.
- [ ] Lọc dữ liệu trước khi gửi, kể cả trường lỗi và phản hồi thô. Mặc định chỉ gửi thông tin cần để đối chiếu. Chỉ cho phép toàn văn với dữ liệu QA được duyệt theo #340.
- [ ] Dùng dữ liệu hư cấu có chuỗi đánh dấu giả cho token, email và nội dung riêng tư. Kiểm các chuỗi này không xuất hiện trong dữ liệu gửi đi và trace đọc lại. Xác nhận đúng trace ID, môi trường và SHA.
- [ ] Thử tắt trace và mô phỏng lỗi kết nối Langfuse. API và checkpoint vẫn hoạt động, QA nhận biết được trace bị thiếu.

# Cho phép đọc và thử hai kết thúc Vải đầu mùa ở /sample/tour

T1 sau khi #982 đã squash vào dev. Nhánh feat/sample-tour-page, nền dev b862a4a4ce2380ff881dd264ea9eb6de41c04ec2.
Refs #980

Mở trực tiếp ở 320 px, tải lại vẫn tiếp tục được, đọc cả hai kết thúc, không gửi yêu cầu API hay ghi vào dự án.
Dự toán 470 dòng cả tài liệu, tối đa 499. Chạy test mới trên nền rồi chạy lại sau thay đổi.
    cd frontend && node tests/sample-direct.browser.cjs
Kỳ vọng ban đầu — Đường dẫn trả 404. Sau thay đổi toàn bộ ca phải qua.
Kiểm thêm hồi quy liên quan trên SQLite hoặc Chrome cách ly. Không dùng dữ liệu thật, không gọi AI.
Dừng nếu mất nội dung, đổi sai thứ tự hoặc phát sinh ghi ngoài dự kiến. Khi cần, hoàn tác theo thứ tự ngược phụ thuộc bằng PR và chạy lại hồi quy trên nền trước đó.

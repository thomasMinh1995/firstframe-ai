Refs #980

## Chuẩn bị bốn cảnh Vải đầu mùa, hai bản PDF và tiến độ dùng thử

Dùng mẫu từ README. Hai bản chỉ khác lời cuối, PDF đúng lựa chọn, phiên sai phải về đầu. Chưa hiển thị liên kết. Sau squash mới làm trang đọc và tương tác, kế tiếp là liên kết, xác thực và kiểm trình duyệt.

Nền `feat/sample-tour-material` → `dev` tại `49aaf0219672da606e6a281d5c6e82010f31b780`. Phần độc lập, dự toán 220 dòng thêm và xóa kể cả test và tài liệu.

Kiểm tra bằng `node frontend/tests/sample-tour.cjs && python -m pytest -q backend/tests/test_sample_tour_pdf.py` trong checkout riêng với fixture, SQLite tạm và AI tắt. Chạy cùng test trước và sau, kỳ vọng thất bại trên nền rồi đạt khi có thay đổi. Chạy thêm `pnpm typecheck && pnpm lint && pnpm test && pnpm build` trong frontend.
Dừng nếu thay đổi dữ liệu dự án hoặc sai nội dung. Khi cần, hoàn tác riêng commit này và kiểm tra lại luồng cũ trên fixture. Không đổi schema dữ liệu.

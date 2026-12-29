# P0 #725 · Sau lượt 29/12

PR 1 · `fix/verify-transfer-and-count` → `dev` · SHA nền `af183b6b5098666e59595c7fab522c6ca1187c51` · Refs #725 · Refs #353. PR độc lập, dự toán 120–260 dòng, dưới 500 dòng kể cả test và tài liệu.

Kiểm hành động đặt trước khi buông nếu nhân vật mang vật đã chia thành phần. Kiểm lời đếm sau xác nhận và trước khi cùng nâng. Giữ phân biệt sai vật, sai người, sai thứ tự, thao tác chỉ dự định. Không suy ra hành động từ trạng thái kết. Bảo toàn nháp cũ khi đổi chính sách.

Trên checkout riêng, SQLite tạm và dotenv tắt, chạy `python -m pytest -q tests/test_verify_transfer_and_count.py` trước và sau sửa. Kỳ vọng trượt đúng lỗi mới trên nền và đạt sau sửa. Chạy suite backend, kiểm frontend và phát lại riêng dữ liệu được phép. Giữ nguyên rubric và ca kín. Nếu hồi quy hoặc mất liên kết nguồn thì dừng, hoàn tác PR riêng và xác minh nháp vẫn đọc được.

Không gọi AI, không bật billing. #353 cần chạy thử ngoại tuyến 4+2, báo người giao trước staging. Giữ mở các issue tới khi có bằng chứng trên một SHA triển khai.

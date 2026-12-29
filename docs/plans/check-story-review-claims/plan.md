# P0 #356 · Sau lượt 29/12

PR 1 · `fix/check-story-review-claims` → `dev` · SHA nền `af183b6b5098666e59595c7fab522c6ca1187c51` · Refs #356 · Refs #353. PR độc lập, dự toán 120–260 dòng, dưới 500 dòng kể cả test và tài liệu.

Giữ đúng phạm vi nhận xét của Critic với lựa chọn tác giả và các thẻ kề nhau. Chặn nhận xét mâu thuẫn thiếu căn cứ, giữ phát hiện đúng, không để mã nội bộ lọt vào thông báo. Dùng lại bước kiểm trước khi công bố. Không đổi nguồn, gán lại nhãn hay thêm lượt gọi.

Trên checkout riêng, SQLite tạm và dotenv tắt, chạy `python -m pytest -q tests/test_check_story_review_claims.py` trước và sau sửa. Kỳ vọng trượt đúng lỗi mới trên nền và đạt sau sửa. Chạy suite backend, kiểm frontend và phát lại riêng dữ liệu được phép. Giữ nguyên rubric và ca kín. Nếu hồi quy hoặc mất liên kết nguồn thì dừng, hoàn tác PR riêng và xác minh nháp vẫn đọc được.

Không gọi AI, không bật billing. #353 cần chạy thử ngoại tuyến 4+2, báo người giao trước staging. Giữ mở các issue tới khi có bằng chứng trên một SHA triển khai.

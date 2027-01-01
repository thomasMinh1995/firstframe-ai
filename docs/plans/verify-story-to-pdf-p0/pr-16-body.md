Refs #356
Refs #353

## Phạm vi

Nhánh `fix/critic-card-label` vào dev, nền `31b5cb0ec16e1ffe01a7a1ecbe96b4a2a41ced75`. Xem [kế hoạch phần 17](plan.md). Xử lý cách Gemini chỉ vị trí thẻ bằng mã trong nhận xét tiếng Việt khi phần dẫn chứng không có dấu trích dẫn. Không chỉnh prompt, checkpoint đã lưu hoặc chính sách gọi lại.

## Kết quả ngoại tuyến

- Trước sửa, cả phản hồi gốc lẫn dữ liệu đã xác thực của ca 06 trên `e756f900` đều dừng ở `invalid_card`. Gemini dùng nhãn thẻ kèm mã trước nội dung không có ngoặc trích dẫn. Quy tắc cũ không nhận diện được vị trí nên bộ kiểm chặn mã trong nhận xét.
- Sau sửa, cả hai dạng cùng hiển thị “Ở đoạn này…”. Chỉ thay nhãn khi nhận xét và lý do đều nêu đúng mã và toàn văn thẻ chính. Không lấy nội dung thẻ bổ trợ để thay thế. Giữ một đích sửa, nguyên văn đề xuất, kết luận chưa đạt và phản hồi gốc. Không tự áp dụng đề xuất. Cần xem xét nhận định của Critic vì hành động được yêu cầu đã có ở đoạn kế tiếp.
- Đối chiếu 15 bản ghi ca 02, 04 và 06 theo khóa yêu cầu. Trong 12 bản khớp, ca vừa sửa hết lỗi và 11 bản còn lại giữ nguyên kết luận, nhận xét, đề xuất, đích sửa và trích dẫn ở cả hai dạng. Loại 3 bản cũ lệch khóa đánh giá trước khi dùng phản hồi. Không đưa dữ liệu riêng vào Git.
- Kiểm thử tập trung theo [mục 17](plan.md) tăng từ 72/76 lên 76/76. Vẫn chặn tham chiếu sai, trích thiếu, mã trong đề xuất hoặc nội dung mơ hồ. Đề xuất không an toàn vẫn bị chặn với `unsafe_suggestion`. Ruff không phát sinh cảnh báo mới trên hai tệp Python.
- Chạy trên nền `599ff3cb`, cập nhật nhánh tới `31b5cb0e` sau khi xác nhận #967 chỉ đổi tài liệu. Frontend cài ngoại tuyến, kiểm kiểu, lint, 63 bộ kiểm thử và build đều đạt.
- Hồi quy backend đạt 2.570/2.570, bao gồm nhóm tập trung, với `python -m pytest -q -n 3 --dist=worksteal --tb=short` trên 84 tệp liên quan. Python chạy cách ly, chặn kết nối mạng, tắt dotenv và chỉ dùng SQLite tạm.
- Playwright mobile đạt 62/62, mỗi kích thước 320 và 390 px đạt 31/31. Dùng bản sao bộ kiểm thử chỉ đổi cổng localhost sang 13356 và 18356 vì cổng mặc định đang bận. Dùng SQLite tạm cùng provider giả.
- Chưa nghiệm thu lại trên staging. Không gọi Gemini, không thay đổi billing. Báo trước khi chạy lại ca 06.

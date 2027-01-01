# PR 5 · Làm rõ thao tác kéo trong lượt tự sửa dàn cảnh

Refs #803

Nhánh `fix/outline-pull-retry` vào `dev`, sau #971 tại
`0980d0ec0ad0cb9412160186043eaab3e06b6c3d`. Dự toán 160 dòng gồm test và tài liệu.

- Chỉ hướng dẫn lại thao tác trên cùng con trượt khi brief và Beginning đủ căn cứ
  tạo attempt_order và cảnh 1 cần sửa. Không đếm chữ kéo trong danh từ thành hành động.
- Giữ số lượt yêu cầu, cảnh đã qua, kiểm tra cục bộ và mặc định Semantic Review.
  Không tự thêm hành động vào kịch bản. Bản sửa vẫn mơ hồ phải dừng trước Writer.
- Chạy `python -m pytest -q tests/test_outline_attempt_anchors.py tests/test_gemini_outline_limit.py`
  trong backend trước sửa và sau sửa. Dự kiến đỏ vì thiếu số lần nhận diện và
  chưa phân phiên bản yêu cầu sửa. Dùng provider giả, kiểm thêm suite liên quan
  và frontend. Không gọi Gemini. Chưa đánh giá chất lượng sinh trên ca độc lập.

## Đối chiếu ngoại tuyến

- Nền có 7 lỗi và 55 ca qua. Sáu ca thiếu pull_attempts, một ca vẫn nhận cấu hình cũ.
  Sau sửa cùng lệnh đạt 62/62, thêm ca kiểm phạm vi và bảo toàn dữ liệu đạt 63/63.
- Phát lại bằng provider giả từ dữ liệu đã lưu của lượt B. Khóa request đầu trùng
  với pilot. Đặt lần lượt hai bản mơ hồ vào vị trí ứng viên đầu để kiểm phản hồi
  sửa, nhận số lần 1 và 0 trên 2, luôn giữ cảnh 2. Khi cấp lại bản sửa mơ hồ,
  cả hai đều bị chặn sau hai lần sinh. Không có lượt gửi thật.
- Giữ nguyên tiêu chí duyệt. Bộ đếm có thể nhận đủ hai lần ngay cả khi thiếu
  mô tả khóa mắc ở giữa. Lượt sửa nhắc lại diễn tiến đã duyệt khi thiếu hoặc
  thừa lần kéo. Không suy ra chất lượng đầu ra mới từ phép thử này.
- Phiên bản outline_repair_policy tăng từ 2 lên 3 do khóa request sửa thay đổi.
  Các lượt nháp cũ khác cấu hình vẫn đọc được, nhưng không thể tiếp tục tự động.
  Không đổi dữ liệu đã lưu hoặc tự gửi lại.

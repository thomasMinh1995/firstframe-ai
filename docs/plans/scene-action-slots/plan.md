# Kiểm chủ thể, hành động và trạng thái vật ở điểm dừng

S1 sau khi #981 đã squash vào dev. Nhánh feat/scene-action-slots, nền dev b862a4a4ce2380ff881dd264ea9eb6de41c04ec2.
Refs #979

Chỉ thêm bộ kiểm tra và test. Giữ cách diễn đạt tương đương, khôi phục đúng thứ tự khi sai chủ thể hoặc thiếu hành động. Chưa nối Writer.
Dự toán 470 dòng cả tài liệu, tối đa 499. Chạy test mới trên nền rồi chạy lại sau thay đổi.
    python -m pytest -q backend/tests/test_scene_action_slots.py
Kỳ vọng ban đầu — Thiếu module scene_action_check. Sau thay đổi toàn bộ ca phải qua.
Kiểm thêm hồi quy liên quan trên SQLite hoặc Chrome cách ly. Không dùng dữ liệu thật, không gọi AI.
Dừng nếu mất nội dung, đổi sai thứ tự hoặc phát sinh ghi ngoài dự kiến. Khi cần, hoàn tác theo thứ tự ngược phụ thuộc bằng PR và chạy lại hồi quy trên nền trước đó.

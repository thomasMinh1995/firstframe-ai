## Kiểm chủ thể, hành động và trạng thái vật ở điểm dừng

Refs #979

Chỉ thêm bộ kiểm tra và test. Giữ cách diễn đạt tương đương, khôi phục đúng thứ tự khi sai chủ thể hoặc thiếu hành động. Chưa nối Writer.
Phần S1 sau #981. Nhánh feat/scene-action-slots vào dev từ b862a4a4ce2380ff881dd264ea9eb6de41c04ec2.
Giữ issue mở để nghiệm thu riêng. Chưa đo mô hình thật hoặc triển khai.
Nếu sai nội dung hoặc ảnh hưởng bản thảo, hoàn tác phần phụ thuộc trước và kiểm lại dữ liệu.

## Kiểm thử
Lệnh chính — python -m pytest -q backend/tests/test_scene_action_slots.py
___

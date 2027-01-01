## Kiểm hồi quy lời thoại khóa, cách diễn đạt và khoảng lặng

Refs #979

Chỉ thêm ca kiểm cho lời thoại, hành động không lời và cách ngắt cảnh. Không sửa Writer.
Phần S3 sau S2. Nhánh fix/scene-voice-regression vào dev từ 7170f9718740b3da4f389717eca535b0f7082435.
Giữ issue mở để nghiệm thu riêng. Chưa đo mô hình thật hoặc triển khai.
Nếu sai nội dung hoặc ảnh hưởng bản thảo, hoàn tác phần phụ thuộc trước và kiểm lại dữ liệu.

## Kiểm thử
Lệnh chính — python -m pytest -q backend/tests/test_scene_voice_and_silence.py backend/tests/test_scene_wording.py
___

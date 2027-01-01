# Kiểm hồi quy lời thoại khóa, cách diễn đạt và khoảng lặng

**[S3 · #991](https://github.com/thomasMinh1995/firstframe-ai/pull/991) đã vào dev tại [`a534bd0d`](https://github.com/thomasMinh1995/firstframe-ai/commit/a534bd0d2a6708f094b9d3d1b5f0746cd6b5444c)** · Kiểm lại hai tệp bên dưới trên Python 3.13 với SQLite tạm, tắt dotenv và dùng provider giả. Đạt 60/60 ca. Phạm vi gồm lời khóa, cách diễn đạt tương đương, hành động không lời, khoảng lặng và điểm dừng. [Checks](https://github.com/thomasMinh1995/firstframe-ai/actions/runs/53110072751), [Mobile](https://github.com/thomasMinh1995/firstframe-ai/actions/runs/53110072743) và [staging](https://github.com/thomasMinh1995/firstframe-ai/actions/runs/53110072754) đã đạt. Giữ #979 mở. [Phiếu G0](../verify-story-to-pdf-p0/next-p0.md#g0-scene-craft) chấm riêng từng model trên đầu ra mới.

S3 sau khi S2 đã squash vào dev. Nhánh fix/scene-voice-regression, nền dev 7170f9718740b3da4f389717eca535b0f7082435.
Refs #979

Chỉ thêm ca kiểm cho lời thoại, hành động không lời và cách ngắt cảnh. Không sửa Writer.
Dự toán 470 dòng cả tài liệu, tối đa 499. Chạy test mới trên nền rồi chạy lại sau thay đổi.
    python -m pytest -q backend/tests/test_scene_voice_and_silence.py backend/tests/test_scene_wording.py
Kỳ vọng ban đầu — Có thể xanh ngay trên S2 vì chỉ bổ sung hồi quy. Sau thay đổi toàn bộ ca phải qua.
Kiểm thêm hồi quy liên quan trên SQLite hoặc Chrome cách ly. Không dùng dữ liệu thật, không gọi AI.
Dừng nếu mất nội dung, đổi sai thứ tự hoặc phát sinh ghi ngoài dự kiến. Khi cần, hoàn tác theo thứ tự ngược phụ thuộc bằng PR và chạy lại hồi quy trên nền trước đó.
Đã cập nhật từ a6742c16d75f98176d63ee34b09cf6cdcf1359b2 sau #977 và #978. Kiểm lại trên nền mới.

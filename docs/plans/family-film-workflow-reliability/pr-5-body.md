## Phát triển diễn biến trong thời lượng từng cảnh

Refs #297 · `fix/develop-scene-beats-for-target-duration` → `dev` · Dự toán 450 dòng

So hai ca công khai, đo thoại và ước tính hành động riêng. Giữ mở, thân, kết, im lặng và mốc đã duyệt. Tránh cử chỉ lặp, không đặt số câu thoại. Thiếu chất liệu thì hỏi tác giả trước khi mở rộng.

- Nền dev ___ · Kiểm `python -m pytest -q tests/test_scene_development.py tests/test_response_beats.py tests/test_performance_and_conversation.py` · Trước/sau ___
- Môi trường, kiểm hồi quy và bằng chứng ___
- Tự review, CI và số dòng ___

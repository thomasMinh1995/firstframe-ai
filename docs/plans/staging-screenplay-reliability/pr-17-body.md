Closes #357

## Phạm vi

- `fix/ground-scene-reactions-and-dialogue-in-the-brief` → dev, dự toán 475 dòng. Tách người nói và xưng hô khỏi lời dẫn. Nhịp im lặng phải nối được phản ứng và hành động. Không đếm câu hoặc thêm thời gian giả để đạt.
- Kiểm đỏ và xanh cùng kỳ vọng bằng `python -m pytest -q tests/test_performance_and_conversation.py`. Ghi SHA dev, bằng chứng và dòng thực tế trước khi mở.
- Chạy bộ liên quan, backend, frontend, mobile trong checkout QA riêng. Xác minh trạng thái điểm dừng và phần chưa đủ dữ liệu ở #385.

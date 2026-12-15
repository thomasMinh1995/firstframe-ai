## Phát triển diễn biến trong thời lượng từng cảnh

Refs #297 · `fix/develop-scene-beats-for-target-duration` → dev `4985cbe807e639d8bf0b32efbd4ae48c62704884` · Dự toán 450 dòng.

Dành cùng số giây cho mở, diễn biến và điểm dừng ở dàn cảnh và Writer khi đủ nhịp. Bảo vệ cặp thử và kẹt để thoại hồi tưởng còn căn cứ. Cho phép cử chỉ ngắn, không thêm sự kiện, người, đạo cụ hay số câu thoại bắt buộc. Nếu cảnh từ 60 giây chỉ có tên người và hành động dừng tay, hỏi tác giả trước khi gọi Writer. Vẫn viết được nhịp dừng ngắn và câu đã có diễn biến.

Phát lại hai đầu ra Writer từ retry-6. Không có lượt sinh mới trong phép đo này. Khóa kéo đạt 9/9, ước tính 57–95 giây. Cúc áo đạt 8/9, 67–108 giây, thiếu Huy giữ vạt áo khi mẹ khâu. Giữ 4/4 mốc cắt. Đo WAV Linh 190 và ước tính hành động từng khối, không cộng thêm thời gian chỉ vì có ngân sách. Cả hai còn ngắn. Giữ issue để kiểm lại chất lượng và PDF minh họa.

- `python -m pytest -q tests/test_duration_writer.py tests/test_duration_pair.py tests/test_scene_development.py tests/test_response_beats.py tests/test_performance_and_conversation.py`. 19/26 trượt trên dev, sau sửa 26/26 và 565 kiểm thử liên quan đạt. Backend 2.786 đạt, 1 bỏ qua.
- Dùng checkout sạch, tắt dotenv, SQLite và dữ liệu QA tạm. Frontend đạt typecheck, lint, 39 bộ test, build và git diff --check. Kiểm trình duyệt luồng kịch bản 320 và 390 px đạt 50/50. Tự review diff trên GitHub và kiểm đúng SHA trước khi squash.
- Giới hạn diff. Tổng 145 dòng (thêm 135, xóa 10). Đã chạy `git diff --check origin/dev...HEAD` và `git diff --numstat origin/dev...HEAD`.

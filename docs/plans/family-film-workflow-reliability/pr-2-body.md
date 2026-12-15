## Giữ ranh giới cảnh khi chuyển từ Story Plan sang dàn cảnh

Closes #328 · `fix/preserve-scene-boundaries-from-story-plan` → dev `211b8c8b8eb3965cf278db492a270c53c07ba81e` · Dự toán 400 dòng.

Giữ cảnh mở đến đúng thao tác dừng trước khi người thân giúp. Với hai cảnh kết bằng hành động rồi câu thoại, dùng diễn biến tác giả nếu xác định được duy nhất ranh giới. Khi thiếu căn cứ thì giữ chỉ dẫn theo cảnh. Giữ đúng người nói và trạng thái vật trước câu kết. Loại phần kể lại cùng chuỗi hành động trên cùng đạo cụ khi ghép phản ứng.

Phát lại sáu cặp phản hồi đã lưu. Critic nhận đúng bản ghép ở 6/6 ca. Kiểm đọc hai ca công khai cho thấy người giúp chỉ đến sau điểm dừng, lời hỏi cuối giữ đúng người. Phép phát lại không thay thế nghiệm thu staging.

- `python -m pytest -q tests/test_mixed_scene_cuts.py tests/test_family_story_turns.py tests/test_outline_cut_handoff.py`. 10/11 trượt trên dev. Sau sửa 11/11 và 260 bài liên quan đạt. Toàn bộ backend trước lần rà trùng thao tác cuối đạt 2.709 bài, 1 bỏ qua. CI kiểm lại trên head.
- Dùng checkout sạch, tắt dotenv, SQLite và dữ liệu QA tạm. Frontend đạt typecheck, lint, 39 bộ test, build và git diff --check. Kiểm trình duyệt luồng kịch bản 320 và 390 px đạt 50/50. Tự review diff trên GitHub và kiểm đúng SHA trước khi squash.
- Giới hạn diff. Tổng 190 dòng (thêm 178, xóa 12). Đã chạy `git diff --check origin/dev...HEAD` và `git diff --numstat origin/dev...HEAD`.

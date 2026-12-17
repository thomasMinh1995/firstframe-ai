## So sánh hai phiên bản Story Mentor trên cùng bộ ca

Closes #498 · Liên quan #96 · `feat/story-mentor-eval` → `dev`

- Dùng checklist hiện tại, 20 ca, khóa chấm riêng và một CLI để lấy hai phản hồi và cộng nhãn người đọc. Giữ nguyên prompt sản phẩm.
- SHA nền `a67f2069b91bf9b80ca9cd0bb663876d104cbf12`. Worktree sạch, SQLite tạm, dotenv tắt, provider giả.
- Đỏ với `python -m pytest -q tests/test_story_mentor_eval.py` vì thiếu `scripts.story_mentor_eval`. Xanh 4 test mới và 9 test về prompt, hội thoại.
- Frontend đạt typecheck, lint, 40 bộ test, build và kiểm tra khoảng trắng.
- Tổng số dòng thêm và xóa — 451 (+451 / −0).

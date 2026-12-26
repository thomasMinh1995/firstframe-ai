Refs #319

## Phạm vi

Nhánh `fix/align-dialogue-with-scene-actions` → `dev`, nền `4788bc69327d0edd897645aab29338be7c97f5ca`. [Kế hoạch](https://github.com/thomasMinh1995/firstframe-ai/blob/fix/align-dialogue-with-scene-actions/docs/plans/align-dialogue-with-scene-actions/plan.md). Dự kiến 360–410 dòng.

- Kiểm lời tự do trong đúng cảnh. Giữ nguyên người nói, lời khóa, các hành động, khoảng im lặng bắt buộc và thứ tự các lượt đã hợp lệ.
- Chạy `python -m pytest -q tests/test_dialogue_retiming.py tests/test_scene_dialogue_timing.py tests/test_result_dialogue_order.py tests/test_writer_filter_benchmark.py tests/test_author_action_sequence.py tests/test_draft_writing_target.py` trước và sau. Trước sửa, câu xin phép muộn và nhận xét sớm bị loại. Sau sửa, chỉ giữ lại nếu có vị trí đủ bằng chứng.
- Kiểm toàn bộ backend trên dữ liệu tạm, `pnpm typecheck && pnpm lint && pnpm test && pnpm build`, mobile 320/390 px và `git diff --check`. Đọc lại trên hai ca công khai, báo riêng phần chưa nghiệm thu.

Nền #834 dùng chính sách 12. Kiểm chính sách 13 với nháp cũ và giữ kiểm tra cử chỉ, bối cảnh trước khi squash.

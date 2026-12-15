## Giữ phản ứng của nhân vật trước điểm dừng

Closes #407

`feat/plan-family-story-turns` → dev `afca2e37b91a13abb9620240017b41842d268b63`. Giữ nguyên schema của model. Tách lựa chọn, phản ứng quan sát được và hình ảnh đã có khi kết. Khi phần thân cần thêm thông tin, dừng cả luồng tự động và từng bước trước dàn cảnh. Tác giả sửa bản đề xuất rồi tiếp tục.

- Trên dev, 17 kiểm thử mới ở `tests/test_family_story_turns.py` trượt. Sau sửa cả 17 đạt. Chạy `python -m pytest -q tests/test_family_story_turns.py tests/test_generate_workflow.py tests/test_story_plan_review_contract.py tests/test_critic_author_choices.py tests/test_outline_cut_handoff.py` đạt 92. Đã sửa lỗi lặp động tác, sai người nói và lấy hình ảnh bị cấm từ câu phủ định.
- Kiểm lại 6 bản ghi 25be508 ngoại tuyến. Cả 6 đầu vào Critic trùng bản đề xuất. 10/13 dẫn chứng điểm dừng giữ nguyên văn. Đọc lại 3 vị trí đổi chữ, hai câu cuối đúng người và không có phản ứng sau câu. Một cảnh giữa giữ phản ứng trước mốc và chỉ thực hiện thao tác dừng một lần. Chưa có bằng chứng cho chất lượng sinh mới trên staging.
- Tắt dotenv, SQLite tạm. Chạy `python -m pytest -q`, `pnpm typecheck && pnpm lint && pnpm test && pnpm build && git diff --check` và `npm run test:browser:screenplay-mobile`. 39 bộ frontend và 50/50 mobile đạt. [Đối chứng trong mã](https://github.com/thomasMinh1995/firstframe-ai/blob/feat/plan-family-story-turns/backend/tests/test_family_story_turns.py).
- Giới hạn diff. Tổng 410 dòng (thêm 382, xóa 28). Đã chạy `git diff --check origin/dev...HEAD` và `git diff --numstat origin/dev...HEAD`.

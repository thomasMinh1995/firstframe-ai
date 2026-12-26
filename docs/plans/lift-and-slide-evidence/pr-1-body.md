Refs #725

## Nhấc lại cùng vật và chuyển vật trên mặt đỡ

Kiểm lần đặt lại giữa hai lần nhấc, kể cả khi cách gọi mặt đỡ thay đổi. Với yêu cầu chuyển vật có căn cứ, tách việc đẩy hoặc kéo về phía người nhận khỏi việc tới đúng vị trí. Dùng chung kiểm tra cho dàn và bản viết. Yêu cầu sửa dẫn đúng câu nhấc thừa và giữ cả lỗi số lượng khi có lỗi thiếu đặt. Tăng phiên bản quy tắc từ 8 lên 9 để nháp cũ vẫn đọc được và không tiếp tục nhầm cấu hình. Giữ nguyên mẫu prompt và giới hạn số lần gọi model.

[Kế hoạch](https://github.com/thomasMinh1995/firstframe-ai/blob/___HEAD___/docs/plans/lift-and-slide-evidence/plan.md) · `fix/track-lifts-and-authored-slides` → `dev` · nền `1e9a9eb35eb4284c002ef7a7df5527f9f99ac90f` · dự toán 310 dòng.

## Bằng chứng

- Backend cách ly, SQLite tạm, tắt dotenv. Chạy `python -m pytest -q tests/test_motion_at_cut.py tests/test_placement_before_release.py tests/test_preparation_at_cut.py tests/test_author_action_sequence.py::test_incompatible_planning_checkpoint_remains_readable_without_any_new_call --tb=short` trước và sau sửa, rồi `python -m pytest -q -rs`. ___LOCAL___
- Frontend chạy `pnpm typecheck && pnpm lint && pnpm test && pnpm build && git diff --check` và `npm run test:browser:screenplay-mobile`. ___UI___
- ___QA___
- Head `___HEAD___`. Tổng dòng thêm và xóa ___DIFF___/499. Chờ nghiệm thu sáu ca riêng trên Staging sau squash.

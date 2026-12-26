Refs #725

## Kiểm hành động theo ngữ cảnh

Kiểm người, hoạt động và nơi trong cùng nhịp mở đầu. Khi mẫu di chuyển bỏ sót, đối chiếu hành động trong câu với người, vật, hướng và thứ tự. Nhận hiệu lệnh dừng có cử chỉ và ý nghĩa rõ trong cùng câu hoặc hai câu liền nhau. Chính sách kiểm nháp 12. Giữ nguyên model, prompt và số lần tự sửa.

[Kế hoạch](https://github.com/thomasMinh1995/firstframe-ai/blob/fix/verify-action-context/docs/plans/action-context/plan.md) · `fix/verify-action-context` → `dev`, nền `4c80f544375dacdf55d58c2cf63cf02f578ff954`. Dự kiến 155–250 dòng.

- SQLite tạm, tắt dotenv. Chạy `python -m pytest -q tests/test_action_context.py tests/test_scene_repair_evidence.py tests/test_opening_activity.py tests/test_required_work.py tests/test_action_order_and_scene_dialogue.py tests/test_dialogue_before_action.py tests/test_author_action_sequence.py tests/test_scene_assembly.py tests/test_work_prerequisites.py --tb=short` trước và sau sửa, rồi `python -m pytest -q -rs`. Ghi kết quả vào PR.
- Frontend `pnpm typecheck && pnpm lint && pnpm test && pnpm build && git diff --check` cùng `npm run test:browser:screenplay-mobile` ở 320/390 px. Kiểm cả hai kích thước.
- Đối chứng theo plan.
- Head `fix/verify-action-context`, tối đa 499/499 dòng thêm và xóa. Sau squash kiểm Staging và HTTPS, chốt ngoại tuyến. Tạm bỏ lượt sinh mới theo quyết định của người dùng.

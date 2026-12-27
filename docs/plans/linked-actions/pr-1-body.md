Refs #725

## Đối chiếu hành động giữa các vế câu

Nhánh `fix/verify-linked-actions` vào `dev`, nền `6b27c35021d42605dfe4fb358b53a668ffe63534`. [Kế hoạch](https://github.com/thomasMinh1995/firstframe-ai/blob/fix/verify-linked-actions/docs/plans/linked-actions/plan.md). Dự kiến 155–280 dòng.

- Dùng lại quan sát khi cùng người chuyển vật vừa nắm, kiểm nhịp nhận biết và đích đến, cho phép mốc kết nguyên văn sau một vế hành động. Vẫn chặn khi thiếu bằng chứng, sai thứ tự hoặc kể tiếp.
- Backend cách ly, tắt dotenv, SQLite tạm. Chạy `python -m pytest -q tests/test_linked_actions.py tests/test_action_context.py tests/test_motion_before_contact.py tests/test_action_observations.py tests/test_author_action_sequence.py tests/test_action_before_stop.py tests/test_preserve_valid_scenes.py tests/test_scene_repair_evidence.py tests/test_outline_cut_handoff.py tests/test_scene_boundary_actions.py --tb=short` trên nền và bản sửa, sau đó `python -m pytest -q -rs`.
- Frontend `pnpm typecheck && pnpm lint && pnpm test && pnpm build && git diff --check`, `npm run test:browser:screenplay-mobile` ở 320/390 px.
- QA ngoại tuyến theo nhãn v1 của #813, #827 và đối chứng #704. Tạm bỏ lượt sinh mới. Xác nhận đúng SHA và HTTPS trên Staging sau squash, giữ #725 mở.

Refs #725

## Kiểm dẫn chứng theo từng cảnh

Giảm chặn nhầm ở thao tác mở đầu, lần kéo và lời đáp. Kiểm các cảnh thiếu tên người trong cùng lượt sửa. Báo khi gắn lại cùng chi tiết sai vị trí. Chính sách kiểm nháp 11. Giữ nguyên model, prompt, thang v1 và số lượt gọi tối đa.

[Kế hoạch](https://github.com/thomasMinh1995/firstframe-ai/blob/fix/verify-scene-repair-evidence/docs/plans/scene-repair-evidence/plan.md) · `fix/verify-scene-repair-evidence` → `dev` · nền `e406f0622b61fe208633fade9bb49e7e4934816b` · dự toán 300–400 dòng.

## Bằng chứng

- Backend cách ly, SQLite tạm, tắt dotenv. Chạy `python -m pytest -q tests/test_scene_repair_evidence.py tests/test_performed_pulls.py tests/test_opening_activity.py tests/test_required_work.py tests/test_timed_replies.py tests/test_motion_at_cut.py tests/test_scene_assembly.py tests/test_scene_boundary_actions.py tests/test_author_action_sequence.py tests/test_locked_prop_location.py --tb=short` trước và sau sửa, rồi `python -m pytest -q -rs`. Ghi kết quả vào PR.
- Frontend chạy `pnpm typecheck && pnpm lint && pnpm test && pnpm build && git diff --check` và `npm run test:browser:screenplay-mobile`. Kiểm 320/390 px.
- QA phát lại cùng văn bản trên hai bản mã.
- Chốt head, tổng dòng và đối chứng trong PR. Nghiệm thu riêng sau squash.

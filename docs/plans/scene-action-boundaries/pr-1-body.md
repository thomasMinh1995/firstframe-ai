Refs #725
Refs #800

## Kiểm mốc đặt vật và lời phối hợp

Đối chiếu động tác cầm rồi đặt trong cùng câu với mốc cuối, phân biệt thiếu động tác và sai mặt đỡ. Tách lời nhờ có người nghe khỏi lần nhấc thật. Kiểm điểm nối nếu vị trí vật ở đầu cảnh trái với hành động ngay trước đó. Cập nhật chính sách kiểm nháp lên 10. Giữ nguyên model, prompt và giới hạn gọi.

[Kế hoạch](https://github.com/thomasMinh1995/firstframe-ai/blob/fix/check-actions-at-scene-boundaries/docs/plans/scene-action-boundaries/plan.md) · `fix/check-actions-at-scene-boundaries` → `dev` · nền `b99edb2dfe62fb366508733586d455e29eee87ea` · dự toán 300–430 dòng.

## Bằng chứng

- Backend cách ly, SQLite tạm, tắt dotenv. Chạy `python -m pytest -q tests/test_scene_boundary_actions.py tests/test_author_action_sequence.py tests/test_reported_exchange.py tests/test_motion_at_cut.py tests/test_preparation_at_cut.py tests/test_distributed_scene_actions.py tests/test_scene_evidence.py tests/test_scene_assembly.py tests/test_placement_before_release.py tests/test_performed_action_handoff.py tests/test_staging_scene_evidence.py --tb=short` trước và sau sửa, rồi `python -m pytest -q -rs`. Ghi kết quả vào PR.
- Frontend chạy `pnpm typecheck && pnpm lint && pnpm test && pnpm build && git diff --check` và `npm run test:browser:screenplay-mobile`. Kiểm 320/390 px.
- QA phát lại cùng văn bản trên hai bản mã.
- Chốt head, tổng dòng và đối chứng trong PR. Nghiệm thu riêng sau squash.

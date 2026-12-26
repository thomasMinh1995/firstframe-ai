Refs #725

Đối chiếu đúng người và trạng thái trong dàn cảnh, lúc ghép và trước khi sang Writer. Tách hướng di chuyển khỏi hành động đặt thật. Không coi trạng thái được nhắc lại lúc buông tay là thao tác đặt. Kiểm thời điểm vượt ngưỡng. [Kế hoạch](https://github.com/thomasMinh1995/firstframe-ai/blob/___HEAD___/docs/plans/family-scene-evidence/plan.md) · `fix/verify-actions-before-scene-cuts` → `dev` · nền `d0ed4ac61c54634393e45146a4de02586175afa9`

- RED trên nền 04 của `python -m pytest -q tests/test_motion_at_cut.py` có 78 trượt và 20 đạt. Lọt thao tác chưa tới đích, sai vai, qua ngưỡng sớm và chặn cả tên vật rút gọn có đủ căn cứ. GREEN 98/98 với cùng lệnh.
- Từ backend chạy `python -m pytest -q tests/test_motion_at_cut.py tests/test_distributed_scene_actions.py tests/test_scene_evidence.py tests/test_staging_scene_evidence.py tests/test_numbered_brief_handoff.py tests/test_action_observations.py tests/test_action_order_and_scene_dialogue.py tests/test_outline_action_sequence.py tests/test_writer_action_sequence.py tests/test_outline_cut_handoff.py` trong checkout cách ly, SQLite tạm, tắt dotenv. ___LOCAL___
- Từ frontend chạy `pnpm typecheck && pnpm lint && pnpm test && pnpm build && git diff --check`. ___UI___
- So sánh quyết định trên nguồn đã lưu, giữ riêng các trường hợp thiếu chứng cứ. Đo sáu ca metric v1 riêng trên đúng SHA sau squash. ___QA___
- Head `___HEAD___` · tổng thêm và xóa ___DIFF___/499 dòng. Giữ issue mở đến khi đủ bằng chứng.

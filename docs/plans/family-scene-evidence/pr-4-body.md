Refs #800

Gắn người, việc, vật, vị trí, diễn tiến và trạng thái với đúng đoạn nguồn. Kiểm vai trò khi một người quan sát người khác hoặc thực hiện hai việc trong cùng câu. Giữ nguyên dữ liệu đã lưu, không đổi schema hay gọi thêm model. [Kế hoạch](https://github.com/thomasMinh1995/firstframe-ai/blob/___HEAD___/docs/plans/family-scene-evidence/plan.md) · `feat/structure-outline-actions` → `dev` · nền `727a800aa7dde67f584622a482fc8c2c78900142`

- RED trên nền 03 của `python -m pytest -q tests/test_action_observations.py` có 72 trượt và 11 đạt. Trong đó 61 bài thiếu hàm observations, 11 bài trượt vì bỏ sót quan sát sau cử chỉ hoặc nhận nhầm. GREEN 83/83 với cùng lệnh.
- Từ backend chạy `python -m pytest -q tests/test_action_observations.py tests/test_distributed_scene_actions.py tests/test_scene_evidence.py tests/test_staging_scene_evidence.py tests/test_numbered_brief_handoff.py` trong checkout cách ly, SQLite tạm, tắt dotenv. ___LOCAL___
- Từ frontend chạy `pnpm typecheck && pnpm lint && pnpm test && pnpm build && git diff --check`. ___UI___
- Đối chiếu NFC/NFD, mã khối, vị trí và bản gốc. Báo thiếu căn cứ nếu không xác định được chủ thể. ___QA___
- Head `___HEAD___` · tổng thêm và xóa ___DIFF___/499 dòng. Giữ issue mở đến khi đủ bằng chứng.

Refs #297

## 03 · Giữ yêu cầu từng cảnh từ brief qua Story Plan đến PDF

Chuyển yêu cầu có số cảnh qua Story Plan, dàn cảnh và Writer. Loại ví dụ và phần tùy chọn khỏi yêu cầu bắt buộc. Kiểm lại người, vật, cảnh và hành động sau khi sửa. Ghi mã băm nguồn tác giả để đối chiếu tới PDF.

[Kế hoạch](https://github.com/thomasMinh1995/firstframe-ai/blob/___HEAD___/docs/plans/family-scene-evidence/plan.md) · `fix/carry-scene-requirements-through-workflow` → `dev` · nền `e03beee0babbb55fde624e937fe7f0827c482884`

- RED trên nền 02 khi chạy `python -m pytest -q tests/test_frozen_author_trace.py tests/test_numbered_brief_handoff.py` có 41 trượt, 2 đạt. Thiếu mã băm và cảnh báo, lọt đổi người, vật hoặc đảo cảnh. GREEN 43/43 với cùng lệnh.
- Từ backend chạy `python -m pytest -q tests/test_frozen_author_trace.py tests/test_numbered_brief_handoff.py tests/test_author_action_sequence.py tests/test_outline_cut_handoff.py tests/test_writer_action_sequence.py tests/test_action_order_and_scene_dialogue.py tests/test_outline_action_sequence.py` trong checkout cách ly, SQLite tạm, tắt dotenv. ___LOCAL___
- Từ frontend chạy `pnpm typecheck && pnpm lint && pnpm test && pnpm build && git diff --check`. ___UI___
- Theo dõi cảnh báo khi không đủ căn cứ. Giữ riêng phép kiểm thiếu hành động và nguồn trích dẫn. Không gán số cảnh theo vị trí phần kể. ___QA___
- Head `___HEAD___` · tổng thêm và xóa ___DIFF___/499 dòng. Giữ issue mở đến khi đủ bằng chứng.

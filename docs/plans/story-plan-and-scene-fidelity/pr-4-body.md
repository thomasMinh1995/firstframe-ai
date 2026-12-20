# Kiểm tra mốc hành động trước khi mở Writer

Refs #297

Fix · `fix/check-action-sequence-before-writing` → `dev` · Nền thực tế `___` · Dự toán +342 / −40 = 382 dòng.
Kế hoạch `docs/plans/story-plan-and-scene-fidelity/plan.md` · PR 4 · Phát hiện hành động sai vị trí ở dàn cảnh trước khi gọi Writer.

## Thay đổi và kiểm tra

- Áp dụng cùng quy tắc trên dàn cảnh do AI đề xuất, dàn cảnh được chọn và đường tiếp tục. Giữ quyền sửa, nguồn và tiến độ đã lưu.
- Từ `backend/`, chạy `PYTHON_DOTENV_DISABLED=1 AUTH_MODE=local python -m pytest -q tests/test_outline_cut_handoff.py tests/test_draft_outline_status.py tests/test_draft_runs.py tests/test_scene_outline.py` trong môi trường kiểm thử cách ly.
- **Đỏ dự kiến** — Cả hành động thực hiện sớm và đúng lúc đều vượt qua kiểm tra đầu vào Writer. Tên ca và bằng chứng trước sửa — ___.
- **Xanh dự kiến** — Sai thời điểm, sai người, thiếu hoặc lặp bị chặn. Trao vé ở quầy và bấm trong khán phòng vẫn qua. Không gọi Writer khi mốc sai. Kết quả trên cùng ca — ___.
- Kiểm bản dàn cảnh có sửa một phần, cảnh cùng địa điểm, điểm cắt, câu phủ định, cách diễn đạt tương đương và mở lại sau dừng. Giữ #297 mở.

## Bằng chứng trước khi đề nghị duyệt

- SQLite tạm, transport giả, đếm lượt gửi và kiểm tra dữ liệu sau tải lại — ___.
- Hồi quy backend, kiểm frontend, mobile khi áp dụng và kiểm diff — ___.
- SHA kiểm tra, tổng dòng thực tế thêm và xóa, giới hạn 499 dòng — ___.
- Phần còn chưa xác minh và cách hoàn tác — ___. Không thay billing, IAM hoặc cấu hình mặc định.

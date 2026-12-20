# Chuyển hành động đã chốt từ đề bài sang đề cương và dàn cảnh

Refs #297

Fix · `fix/preserve-author-action-sequence` → `dev` · Nền thực tế `___` · Dự toán +362 / −36 = 398 dòng.
Kế hoạch `docs/plans/story-plan-and-scene-fidelity/plan.md` · PR 3 · Giữ mốc hành động khi đề bài chỉ rõ địa điểm và thứ tự bằng văn xuôi.

## Thay đổi và kiểm tra

- Gắn nguồn đã chốt vào đúng cảnh trong dữ liệu Planner và dàn cảnh. Kiểm lại khi đề cương khác ý tác giả. Giữ hành vi cũ cho yêu cầu đánh số và dữ liệu chưa xác định.
- Từ `backend/`, chạy `PYTHON_DOTENV_DISABLED=1 AUTH_MODE=local python -m pytest -q tests/test_outline_cut_handoff.py tests/test_outline_direction_handoff.py tests/test_scene_suggestions.py tests/test_duration_handoff.py` trong môi trường kiểm thử cách ly.
- **Đỏ dự kiến** — Đọc được giới hạn hai cảnh nhưng thiếu mốc ở cảnh sau khi đề bài dùng “đầu” và “sau”. Tên ca và bằng chứng trước sửa — ___.
- **Xanh dự kiến** — Cảnh sau nhận đúng người, hành động, đối tượng và thứ tự. Ca mở hộp cũng đạt, nguồn chưa rõ không bị áp đặt. Kết quả trên cùng ca — ___.
- Kiểm câu làm rõ, thay đổi phiên bản, chỉ dẫn đánh số, thời lượng và khóa câu thoại. Bàn giao cho PR 4, chưa đóng #297.

## Bằng chứng trước khi đề nghị duyệt

- SQLite tạm, transport giả, đếm lượt gửi và kiểm tra dữ liệu sau tải lại — ___.
- Hồi quy backend, kiểm frontend, mobile khi áp dụng và kiểm diff — ___.
- SHA kiểm tra, tổng dòng thực tế thêm và xóa, giới hạn 499 dòng — ___.
- Phần còn chưa xác minh và cách hoàn tác — ___. Không thay billing, IAM hoặc cấu hình mặc định.

# Giữ hành động qua Writer, bản đã lưu và PDF

Refs #297

Fix · `fix/verify-screenplay-action-sequence` → `dev` · Nền thực tế `___` · Dự toán +360 / −44 = 404 dòng.
Kế hoạch `docs/plans/story-plan-and-scene-fidelity/plan.md` · PR 5 · Giữ mốc đã duyệt cả khi Writer viết lại hoặc chỉ sửa một số khối.

## Thay đổi và kiểm tra

- Kiểm đúng cảnh và bản xem trước bằng dữ liệu đã ghép. Đối chiếu bản được chọn với bản đọc lại và PDF, giữ phần ngoài phạm vi chỉnh sửa.
- Từ `backend/`, chạy `PYTHON_DOTENV_DISABLED=1 AUTH_MODE=local python -m pytest -q tests/test_screenplay_writing.py tests/test_short_film_ending.py tests/test_screenplay_pdf.py tests/test_draft_runs.py` trong môi trường kiểm thử cách ly.
- **Đỏ dự kiến** — Writer có thể bỏ, lặp hoặc chuyển mốc dù dàn cảnh đầu vào đúng. Tên ca và bằng chứng trước sửa — ___.
- **Xanh dự kiến** — Từ chối đầu ra AI sai, bản hợp lệ giữ nguyên thứ tự và người thực hiện qua lưu và xuất PDF. Kết quả trên cùng ca — ___.
- Đối chiếu riêng hai phim gia đình, lời thoại, điểm cắt, thời lượng và PDF kèm ảnh. Ca 90 giây chưa thay thế các tiêu chí còn mở của #297.

## Bằng chứng trước khi đề nghị duyệt

- SQLite tạm, transport giả, đếm lượt gửi và kiểm tra dữ liệu sau tải lại — ___.
- Hồi quy backend, kiểm frontend, mobile khi áp dụng và kiểm diff — ___.
- SHA kiểm tra, tổng dòng thực tế thêm và xóa, giới hạn 499 dòng — ___.
- Phần còn chưa xác minh và cách hoàn tác — ___. Không thay billing, IAM hoặc cấu hình mặc định.

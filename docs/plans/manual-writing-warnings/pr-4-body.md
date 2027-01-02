Refs #965

## P0 · 04 · Xác nhận để tự viết

Với ý tưởng yêu cầu hai cảnh và dàn cảnh mới có một, tác giả có thể mở bản trắng cho đúng một cảnh đã lưu sau khi xác nhận. API không tạo thêm cảnh, không gọi model và không coi dàn cảnh là đã đạt kiểm tra của Writer.

### Hợp đồng cho PR 05

1. Gọi `POST /api/projects/{id}/screenplay` với `revision` và `request_id` như cũ. Khi có cảnh báo được phép xác nhận, HTTP 422 giữ `detail` dạng chữ và trả `code=manual_writing_warning`. Đọc `params.scene_count`, `params.minimum_scenes` và `params.confirmation`.
2. Chỉ sau khi tác giả đồng ý, gửi lại cùng yêu cầu kèm `confirmation` nguyên vẹn. Dữ liệu này gồm `revision`, `outline_id`, `outline_version` và `codes`. Hai mã hỗ trợ là `scene_count_below_minimum` và `cut_point` cho mốc hành động hoặc dừng tay. Không suy ra mã từ thông báo. Khi nhận 409, đối chiếu lại bản đã lưu và xin xác nhận mới.
3. Máy chủ kiểm lại toàn bộ dàn cảnh trước khi lưu lịch sử. Lỗi chữ ở cảnh khác, thiếu tiêu đề hoặc diễn tiến, vượt số cảnh, thiếu cảnh đã khóa thời lượng và các lỗi chưa phân loại vẫn chặn. Không áp dụng cho bản nhập. Thử lại request_id đã lưu trả dự án hiện tại.
4. Máy chủ ghi ID kịch bản đã xác nhận vào trường tùy chọn `manual_warning_screenplay_ids` của dự án. Chỉ các bản này phải kiểm lại nguồn đã đóng băng trước khi gọi Writer, kể cả khi khôi phục từ lịch sử. Sinh tự động và chọn PDF không nhận trường xác nhận. Không đổi cấu trúc cơ sở dữ liệu hoặc nội dung snapshot. Giao diện và cảnh báo trước khi xuất sớm thuộc PR 05.

### Kiểm thử

- Từ `backend`, dùng Python 3.13, SQLite tạm và provider giả. Trên `599ff3cb`, ba ca đầu của `python -m pytest -q tests/test_manual_writing_warnings.py` trả `invalid_request` thay vì mã cảnh báo mới. Chạy lại để kiểm M07, M08, lịch sử và thử lại.
- Chạy `python -m pytest -q -n 2 --dist worksteal`. Đối chiếu thêm `python -m pytest -q tests/test_author_first.py` trên bản sao với test của #954.
- Nếu phát hiện ghi sai phiên bản hoặc tạo nội dung ngoài ý muốn, tạm ngừng Writer cho các dự án đã xác nhận và kiểm tra bản sao trước khi quay lui. Mã cũ đọc được nội dung nhưng có thể bỏ trường ID mới khi lưu.

Nhánh độc lập `fix/manual-writing-warnings` vào `dev`. Giữ issue mở cho bước nghiệm thu giao diện.

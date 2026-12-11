## Phạm vi

Lưu thời lượng người dùng chọn cùng brief. Dùng lựa chọn đó trong Story Plan, dàn cảnh và Writer. Hiện thời lượng mục tiêu của bản đã chọn trên PDF. Giữ brief cũ có mốc hoặc khoảng thời lượng ở dạng chữ.

## Kiểm chứng

- RED trên `7224349` · 4/4 ca qua API tới PDF nhưng thiếu thời lượng mục tiêu.
- GREEN · Kiểm 120, 135, 180 giây và khoảng 120–180 giây ở đầu vào model, Writer, PDF và bản đã chọn sau khi sửa brief. Backend 1038 đạt, 1 bỏ qua.
- Frontend · Typecheck, lint, 37 suite, build và diff. Browser mobile 48/48 ở 320/390 px, gồm chọn 135 giây và tải lại.
- SQLite tạm, dotenv tắt, deps theo lockfile. Sau squash chạy lại 6 ca trên dev và đối chiếu trace với metric v1.
- Số dòng thêm + xóa · 256

Closes #324

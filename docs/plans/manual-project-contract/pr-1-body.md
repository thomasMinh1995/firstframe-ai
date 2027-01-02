Refs #951

## Phạm vi

Kiểm thử API từ dự án trắng đến hai bản PDF của “Chiếc ô cũ”. Mỗi lần mở lại dùng một ứng dụng mới trên cùng SQLite tạm. Cảnh đầu không có thoại. Cảnh sau thay một câu của bác sửa xe. Đối chiếu tên phim, tiêu đề cảnh, hành động, người nói và lời thoại theo đúng thứ tự, kể cả khi tải lại PDF cũ sau khi sửa.

## Bằng chứng

- Nền dev `0388888e`. Chỉ thêm kiểm thử và tài liệu PR 01. Không thay runtime, không dùng dữ liệu thật hay gọi model.
- RED/GREEN cho thay đổi hành vi không áp dụng vì API hiện có đã hỗ trợ luồng này. Hai đối chứng âm trong bản sao tạm đều bắt được lỗi ở cả hai cấu hình. Chọn nhầm PDF làm sai lời thoại. Gọi thử phương thức provider bị chặn và bị phát hiện ngay cả khi bắt ngoại lệ.
- Python 3.13, SQLite tạm, tắt dotenv. `python -m pytest -q tests/test_author_first.py` đạt cả hai cấu hình disabled và ollama. Bộ hồi quy liên quan đạt 187/187. Ruff đạt.
- Frontend chạy `pnpm typecheck && pnpm lint && pnpm test && pnpm build && git diff --check` thành công với 63 bộ kiểm thử. Không thay đổi giao diện. Chưa nghiệm thu hành trình thủ công trên trình duyệt.

Phần tiếp theo của P0 vẫn cần lối tạo khung thủ công trong Workspace. Không merge trong phạm vi PR này.

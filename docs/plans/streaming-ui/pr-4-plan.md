# Streaming UI 04 · Kho trạng thái lượt theo dự án

Tính năng `feat/stream-operation-store` → `dev` tại `3525303296bfa636a61e4e96122daea0c1f6db5d` · [#694](https://github.com/thomasMinh1995/firstframe-ai/issues/694) · Độc lập · [Tiêu chí](pr-4-body.md). Dự toán 420 dòng. Trần 499 dòng thêm và xóa.

Đăng ký lượt và dừng có điều kiện trong cùng SQLite với ProjectStore. Kiểm chủ, phiên bản nguồn, đích và yêu cầu trùng trước khi giao quyền chạy. Chưa mở API hay thay đổi đường gọi model.

## Kiểm tra

Thêm `tests/test_stream_operations.py`, chạy trên code nền. Kỳ vọng hai tiến trình không phân xử được quyền chạy trước khi có bản ghi chung. Dùng SQLite mới trong tmp_path, tắt dotenv. Kiểm lại cạnh tranh, hết hạn, quyền, DB cũ và vòng đời cùng `test_project_ownership.py` và `test_test_environment_isolation.py`.

Chạy `pnpm typecheck && pnpm lint && pnpm test && pnpm build && git diff --check` từ frontend. Đối chiếu diff và số dòng với GitHub, tự review và kiểm mọi job CI trên SHA cuối trước bàn giao.

## Quy tắc lưu

- Tạo bảng khi dùng lần đầu. `ProjectStore.stream_operations(project_id, owner_uid=...)` kiểm chủ ngay trong giao dịch. Chủ rỗng chỉ khớp dự án local chưa gán. Mỗi lần nhận quyền kiểm dự án, mã lượt, loại, revision, đích và đầu vào đã chuẩn hóa. Chỉ tiến trình thắng nhận mã worker. Khi gọi lại cùng dữ liệu, trả trạng thái ngay cả khi dự án đã có phiên bản mới.
- Không giữ khóa trong lúc gọi AI. Báo tiến độ gia hạn worker. Chọn 90 giây cho Góp ý (ngân sách 60 giây), 240 giây cho Viết và sửa, Làm rõ, phản hồi và dàn cảnh, 600 giây cho Story plan và phác hình. Khi truy cập lại, lượt quá hạn chuyển sang `interrupted`. Phải có bằng chứng trong dự án để đối chiếu, không tự chạy lại.
- Nếu yêu cầu dừng tới trước, worker chỉ có thể xác nhận đã dừng. Khi lưu thắng, kết quả và trạng thái chốt trong cùng giao dịch. Hàm cập nhật chỉ sửa dữ liệu SQLite đã đọc, không gọi dịch vụ bên ngoài. Giữ bản tác giả nếu revision đổi.
- Chọn cửa sổ 7 ngày cho chi tiết lượt đã kết thúc. Dọn tiến độ, mã kết quả và mốc kết thúc khi truy cập sau hạn. Giữ khóa, loại thao tác, revision, dấu vân tay và trạng thái để chặn chạy trùng đến khi xóa dự án. Không sao chép nội dung tác giả vào bảng.

## Bằng chứng

- Đỏ tại `3525303296` khi chạy `python -m pytest -q tests/test_stream_operations.py -k 'one_worker_across_processes or reopen_and_match'`. Cả hai tiến trình thiếu phương thức đăng ký lượt trong ProjectStore.
- Xanh khi chạy `python -m pytest -q tests/test_stream_operations.py tests/test_project_ownership.py tests/test_test_environment_isolation.py tests/test_sqlite_recovery.py tests/test_sqlite_permissions.py tests/test_authentication.py tests/test_projects.py` (86 ca). Đặt `PYTHON_DOTENV_DISABLED=1`, `AUTH_MODE=local`. Dùng SQLite tạm theo từng test và provider giả.
- Thử thêm 4 tiến trình gửi 200 yêu cầu trên 50 mã. Đúng 50 quyền chạy. Đua kết thúc và yêu cầu dừng trên từng mã cho 32 lượt hoàn tất, 18 lượt hủy, 50 kết quả cuối. Revision giữ nguyên, `PRAGMA integrity_check` đạt.
- Ruff đạt trên mã và test đã sửa. `mypy --follow-imports=silent` đạt trên 3 module ứng dụng. Chuỗi kiểm frontend đạt 48 bộ và build. Không thay đổi endpoint hoặc UI.
- Bổ sung ca hồi quy cho hai route `analyze` và `clarify`. Lần đầu `claim` từ chối `clarify`. Sau sửa, chấp nhận từng loại riêng và từ chối dùng chung mã cho hai thao tác khác nhau.

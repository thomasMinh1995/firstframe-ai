# PR 4 · Lưu trạng thái lượt xử lý theo dự án

P0 · `feat/stream-operation-store` → `dev` · Độc lập · [Kế hoạch, vòng đời và lệnh kiểm](https://github.com/thomasMinh1995/firstframe-ai/blob/feat/stream-operation-store/docs/plans/streaming-ui/pr-4-plan.md)

Thêm kho lượt xử lý trong SQLite của ProjectStore. Bảng được tạo khi dùng lần đầu. Chưa mở API, chưa bật hủy ở giao diện.

- [x] Hai tiến trình tranh cùng mã chỉ cấp quyền một lần. Yêu cầu trùng khớp nhận trạng thái cũ, sai đầu vào bị từ chối. Tiến độ không tăng revision.
- [x] Kiểm chủ và dự án cho mỗi thao tác. Lưu kết quả và chốt trạng thái trong cùng giao dịch. Lệnh dừng cạnh tranh với hoàn tất chỉ có một kết quả cuối. Worker quá hạn mất quyền ghi.
- [x] Mở lại DB, nâng cấp DB cũ, giữ dấu chống chạy trùng sau 7 ngày và xóa theo dự án. Chỉ lưu metadata.

Đỏ trên `3525303296` vì chưa có phương thức nhận lượt. Xanh cùng ca, 85 ca backend liên quan, 48 bộ frontend, typecheck, lint, build, diff check, Ruff và mypy. Thử thêm 200 yêu cầu từ 4 tiến trình cho 50 mã, đúng một quyền chạy mỗi mã.

Quay lui bằng cách ngừng dùng kho mới, giữ nguyên bảng và dữ liệu dự án. Tổng 483 dòng thêm và xóa.

Closes #694

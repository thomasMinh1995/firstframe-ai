# Auth 1 — Chủ sở hữu dự án ở tầng lưu trữ

Thêm `owner_uid` vào hàng dự án. Mở được SQLite cũ và giữ JSON, revision,
ảnh cùng các thao tác lưu hiện tại. Sau khi có UID, caller nội bộ có thể
lọc danh sách theo owner và xác nhận dự án thuộc UID đó.

- Nhánh `feat/ha01-project-ownership` vào `dev`, squash merge.
- Tổng số dòng thêm và xóa ___ (dưới 500).
- RED tại `dev` ___
- GREEN với cùng test ___
- Hồi quy SQLite và kiểm lệnh gán owner ___
- Typecheck, lint, test, build và diff check ___
- Dữ liệu tổng hợp, SQLite tạm và dotenv tắt ___

Với dự án legacy, người vận hành chọn DB đã sao lưu, đúng project và UID
rồi chạy `python -m app.application.project_ownership --database <file>
--project <id> --uid <uid>` từ thư mục `backend`. Chỉ gán được khi owner
đang trống. Phân quyền HTTP thuộc Auth 3. Test Postgres thuộc PG 1.

Closes #___

Closes #247

## Thay đổi

- Thêm checklist staging cho Google Login, phân quyền dự án và dữ liệu nội bộ.
- Ghi quy trình gán chủ dự án SQLite cũ sau sao lưu và liên kết từ README.

## Kiểm chứng

- RED/GREEN không áp dụng cho PR tài liệu.
- Qua 19 ca xác thực với tài khoản giả và SQLite tạm. Đã đối chiếu cấu hình, lệnh gán UID và liên kết tài liệu.
- Typecheck, lint, 31 bộ test frontend, production build và kiểm tra diff đều qua trên baseline `11c1ce8`.
- Tổng dòng thêm và xóa là 80.

Closes #245

## Thay đổi

- Nâng Next.js và khóa phiên bản sharp đã vá trong cây phụ thuộc của bộ tối ưu ảnh.
- Thêm kiểm tra hồi quy phiên bản vào bộ test frontend.

## Kiểm chứng

- RED trên `f6f4920` và xác nhận lại trên `fa9923d`. Test báo Next.js `15.5.19` và sharp `0.34.5` thấp hơn mức đã vá.
- GREEN sau khi cập nhật lockfile. Bản cài qua `npm ci` phân giải Next.js `15.5.29` và sharp `0.35.6`, tạo PNG thành công.
- Typecheck, lint, 32 bộ test frontend, production build và kiểm tra diff đều qua.
- Tổng dòng thêm và xóa là 448.

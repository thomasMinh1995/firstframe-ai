Refs #894

## P29 · Giữ đúng lời thoại khi PDF đổi khổ

- `fix/pdf-continuation-page-width` → `dev`, nền `cb77229ff624d411cc32b0316650a6020bf9ba59`. Dự toán 120–270 dòng gồm sửa lỗi, test và tài liệu.
- Từ `frontend`, chạy `node tests/pdf-dialogue.cjs` và `pnpm test` trên mã nền rồi chạy lại sau sửa. Đỏ khi tên tiếp trang lọt vào lời hoặc có thể xác nhận sai sau một lần duyệt. Xanh khi dòng 3 và 6 cùng người nói, dòng 4–5 chỉ ở nguồn và cảnh mới ở dòng 7.
- Kiểm `pnpm typecheck && pnpm lint && pnpm test && pnpm build && git diff --check`. So 10 biến thể tổng hợp, kiểm trình duyệt VI/EN và mở lại trên SQLite riêng. Trên staging sau khi triển khai, kiểm các cặp đổi khổ tới trước khi tạo dự án.
- Head, diff và kết quả trước/sau · ___
- Nghiệm thu, giới hạn và bước tiếp · ___

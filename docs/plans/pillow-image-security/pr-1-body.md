Closes #249

## Thay đổi

- Nâng Pillow ở backend và MFLUX, giới hạn bộ đọc ảnh ở PNG.
- Kiểm thử hồi quy hai lần mở ảnh bằng dữ liệu tổng hợp.

## Kiểm chứng

- RED tại `5406e9b`. Test thấy hai lần mở ảnh thiếu giới hạn định dạng. GREEN sau khi cả hai lần mở chỉ dùng PNG.
- Qua 51 ca ảnh, PDF và xác thực với SQLite tạm, Pillow 13.0.0 và FastAPI 0.165.2. Pillow 13.0.0 nạp được trong Python của MFLUX. Smoke GPU vượt 180 giây.
- Typecheck, lint, 31 bộ test frontend, production build và kiểm tra diff đã qua.
- Tổng dòng thêm và xóa là 63.

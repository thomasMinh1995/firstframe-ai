Refs #894

## P32 · Số trang và mã cảnh trong phần chỉ lưu nguồn

- `fix/pdf-verified-layout-source` → `dev`, nền `846e78720889fe8e319b5fd80834cf88ae1237c7`. Dự toán 290–470 dòng. Xem [kế hoạch P32–P34](p32-p34.md).
- Từ `frontend`, chạy `pnpm test` (gồm `node tests/pdf-review.cjs <thư-mục-đã-biên-dịch>`) trước và sau. Trước sửa, số và mã đã khớp vẫn cần chọn nhóm. Sau sửa, chỉ các dòng có đủ bằng chứng được đưa vào phần tự nhận diện. Kiểm sửa một mã, đổi vai, sửa tiêu đề, trả dòng, trả nhóm và hoàn tác.
- Chạy `pnpm typecheck && pnpm lint && pnpm test && pnpm build && git diff --check`. Kiểm Chrome VI/EN 320, 390 và 1.440 px, bàn phím, bộ PDF tổng hợp và lưu, mở lại, xuất trên SQLite cách ly.
- So từng vị trí A–E ngoại tuyến trước thao tác với P31. Giữ nguyên nguồn, cảnh, lời, quyết định và dòng chặn. Dừng nếu thiếu thông tin hoặc ghi khi chưa xác nhận.
- Head, diff, bằng chứng đỏ và xanh · ___
- Kết quả, giới hạn và bước tiếp · ___

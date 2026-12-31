Refs #894

## P33 · Giữ Unicode khi hai ký tự đều được in

- `fix/pdf-unicode-width-review` → `dev`, nền `d108643bc7684f35ce8d56cd3f0c4d18b8ffc8e2`. Dự toán 160–320 dòng. Xem [kế hoạch P32–P34](p32-p34.md).
- Từ `frontend`, chạy `node tests/pdf-vni.cjs` và `node tests/pdf-import.browser.cjs` với bộ PDF, Chrome và SQLite cách ly trước và sau. P32 yêu cầu duyệt cả hai cách in. P33 chỉ bỏ cờ khi cách in hai ký tự có đủ đối chứng. Kiểm bản VNI, cụm tách, phông tỉ lệ, cờ khác trên cùng dòng và lượt, chọn tay và hoàn tác.
- Chạy `pnpm typecheck && pnpm lint && pnpm test && pnpm build && git diff --check`. Kiểm VI, EN, trộn, lưu, mở lại và xuất. So từng vị trí A–E ngoại tuyến với P32 trước thao tác. Dừng nếu đổi chữ, vai, thứ tự, mất cảnh báo độc lập hoặc ghi trước xác nhận.
- Head, diff, bằng chứng đỏ và xanh · ___
- Kết quả, giới hạn và bước tiếp · ___

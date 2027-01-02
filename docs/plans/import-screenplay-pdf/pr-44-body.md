Refs #894

## P44 · Đối chiếu thoại hai cột và cập nhật P44–P46

- `docs/pdf-column-dialogue` → `dev`, nền `e03cb3450675be453e0091dd0fa93f654a9786fe`. [Kế hoạch](p44-p46.md). Dự toán 100–200 dòng kể cả tài liệu.
- Đọc D8, D30, D114, kiểm 21 dòng và 20 chặn. Chỉ thử hỗ trợ nếu có trường hợp giữ đúng người, lời, nhịp và thứ tự. Dừng khi cần đổi hợp đồng dữ liệu.
- Từ frontend chạy `pnpm typecheck && pnpm lint && pnpm test && pnpm build && git diff --check`. Đối chiếu PDF v2 trên mẫu tổng hợp với backend cách ly. Nếu đổi UI, chạy thêm browser VI/EN và mobile.
- Đỏ/xanh hoặc N/A và lý do · ___
- Kết quả, SHA staging, giới hạn và quyết định · ___
- Head, diff và kiểm tra tại máy · ___

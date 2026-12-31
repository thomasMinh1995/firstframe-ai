Refs #894

## P34 · Giữ đúng lượt thoại và giảm dòng cần duyệt

- `fix/pdf-dialogue-and-source-review` → `dev` tại `84464e99be680155dd8f1ee8400203df2d9117df`. Dự toán 330–480 dòng. Xem [kế hoạch](p32-p34.md).
- Chạy cùng ca `tests/pdf-review.cjs` trước và sau với TypeScript đã biên dịch. Đo A–E ngoại tuyến sau từng nhóm. So từng vị trí, câu, tên, khoảng thoại, cảnh, dòng nguồn và dòng chặn. Chỉ ghi số tổng hợp.
- Từ `frontend`, chạy `pnpm typecheck && pnpm lint && pnpm test && pnpm build && git diff --check`. Kiểm Chrome, SQLite cách ly, VI, EN, trộn, duyệt, sửa, hoàn tác, hủy, lưu, mở lại và xuất. Dừng nếu sai vai, mất chữ, thiếu quyết định hoặc tạo trùng.
- Head, số dòng, kiểm thử đỏ và xanh · ___
- Kết quả và giới hạn · ___

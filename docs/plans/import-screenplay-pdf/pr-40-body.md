Refs #894

## P40 · Duyệt tên và lời qua trang

- `feat/pdf-turn-pair-review` → `dev` tại `4323b273fcd8b3afd11291ba06ba1a52b143934b`. [Kế hoạch P38–P40](p38-p40.md). Dự toán 140–260 dòng.
- Duyệt chung hai cờ của một lượt nguyên vẹn. Giữ duyệt riêng và hoàn tác. Không đổi parser, API hoặc dữ liệu lưu.
- Trong frontend, chạy `pnpm typecheck && pnpm lint && pnpm test && pnpm build && git diff --check`. Kiểm `node tests/pdf-import.browser.cjs`, `node tests/pdf-reader.browser.cjs` và `node tests/pdf-lifecycle.browser.cjs` với bộ mẫu và SQLite cách ly.
- Trước sửa, ca qua trang chưa có lựa chọn duyệt chung. Sau sửa, chỉ hai cờ được xác nhận, dữ liệu gửi trùng duyệt riêng và sửa lời mở lại cả hai.
- Head và diff · ___
- Giao diện, hồi quy A–E và giới hạn · ___

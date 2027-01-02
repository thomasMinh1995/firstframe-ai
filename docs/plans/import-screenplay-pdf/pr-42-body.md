Refs #894

## P42 · Duyệt và đến dòng tiếp

- `feat/pdf-approve-and-next` → `dev`, nền `d22f10d38b080e37fb25d703b256d835da7a6072`. [Kế hoạch P41–P43](p41-p43.md). Dự toán 80–160 dòng gồm tài liệu.
- Chỉ duyệt dòng thường đang chọn rồi tới cờ tiếp theo. Giữ duyệt tại chỗ, giữ các lựa chọn đặc biệt và giới hạn lịch sử 20 lần.
- Từ frontend chạy `pnpm typecheck && pnpm lint && pnpm test && pnpm build && git diff --check`, `node tests/pdf-import.browser.cjs`, `node tests/pdf-reader.browser.cjs` và `node tests/screenplay-mobile.browser.cjs`. Thử riêng checkApproveNext trước và sau sửa, từ thiếu nút đến 9 → 5 thao tác cho 5 dòng.
- Đỏ và xanh · ___
- Head và diff · ___
- UI, hồi quy A–E và giới hạn · ___

Refs #894

## P41 · Thứ tự và vai trong cụm hai cột

- `fix/pdf-column-order-preview` → `dev`, nền `57e4ead3fde93b98f13bc86b9991d72f4cc14051`. [Kế hoạch P41–P43](p41-p43.md). Dự toán 80–160 dòng gồm tài liệu.
- Dùng lại vùng đối chiếu và vai hiện tại. Giữ nguyên dữ liệu nhập, thứ tự, chặn, duyệt và hoàn tác.
- Trong frontend chạy `pnpm typecheck && pnpm lint && pnpm test && pnpm build && git diff --check`, `node tests/pdf-import.browser.cjs` và `node tests/pdf-reader.browser.cjs`. Kiểm trước sửa và sau sửa bằng checkColumns trên MIX-2.
- Đỏ và xanh · ___
- Head và diff · ___
- UI, hồi quy A–E và giới hạn · ___

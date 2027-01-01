Refs #894

## P38 · Đối chiếu hai cột trong ngữ cảnh PDF

- `feat/pdf-column-context` → `dev` tại `49aaf0219672da606e6a281d5c6e82010f31b780`. [Kế hoạch P38–P40](p38-p40.md). Dự toán 180–300 dòng.
- Hiển thị hai nhóm dòng nguồn khi bố cục rõ. Giữ cách duyệt từng dòng khi mơ hồ. Không tự sửa vai, thứ tự, dữ liệu gửi hoặc trạng thái duyệt.
- Từ frontend, chạy `node tests/pdf-layout.cjs`, `pnpm typecheck && pnpm lint && pnpm test && pnpm build && git diff --check`. Kiểm Chrome qua `node tests/pdf-import.browser.cjs` và `node tests/pdf-reader.browser.cjs`.
- Head, diff, kết quả trước và sau sửa · ___
- Giao diện, hồi quy và giới hạn · ___

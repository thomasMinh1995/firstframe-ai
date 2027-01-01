Refs #894

## P39 · Hai lựa chọn cho dòng đầu phim

- `feat/pdf-opening-source-action` → `dev` tại `a534bd0d2a6708f094b9d3d1b5f0746cd6b5444c`. [Kế hoạch P38–P40](p38-p40.md). Dự toán 60–130 dòng.
- Thêm “Chỉ giữ ở nguồn” cạnh “Gắn vào đầu cảnh 1”. Chỉ dùng cho dòng chưa sửa và không thể kéo theo thay đổi ở dòng khác. Giữ nguyên PDF v2.
- Từ frontend, chạy `pnpm typecheck && pnpm lint && pnpm test && pnpm build && git diff --check`, `node tests/pdf-import.browser.cjs` và `node tests/pdf-reader.browser.cjs`.
- Head và diff · ___
- Kiểm thử trước và sau sửa · ___
- Kiểm tra giao diện, hồi quy và giới hạn · ___

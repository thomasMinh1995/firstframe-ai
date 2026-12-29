Refs #894

## P04 · Dựng dòng PDF

- feat/pdf-import-layout → dev, nền c2eb7cb74af1db60a853c4aaa9c29a50393a738d. Dự toán 240–360 dòng.
- Trong frontend cách ly · `node tests/pdf-layout.cjs`. Đỏ khi thiếu bộ dựng dòng, xanh khi giữ đủ vùng và tách số cảnh, cột, đầu trang.
- `pnpm typecheck && pnpm lint && pnpm test && pnpm build && git diff --check`, Chrome chạy lại 24 mẫu.
- SHA, số dòng và kết quả · ___

Refs #894

## P02 · Đọc lớp chữ PDF trong worker cục bộ

- feat/pdf-import-reader → dev, nền a2de0ba45bcb8a8ef312e522ed36c0a1b6e8bd35, 445–495 dòng dự kiến.
- Trong frontend cách ly · `node tests/pdf-reader.browser.cjs` với Chrome, Playwright và PDF tổng hợp P01. Đỏ khi chưa có bộ đọc, xanh khi đọc đủ trang và hủy được.
- `pnpm typecheck && pnpm lint && pnpm test && pnpm build && git diff --check`
- SHA, số dòng, kết quả và giới hạn · ___

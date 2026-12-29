Refs #894

## P05 · Nhận diện cảnh và lời thoại PDF

- feat/pdf-import-dialogue → dev, nền 867568638a67d0f22587504c242ef90e8b73f708. Dự toán 260–390 dòng.
- Frontend cách ly · `node tests/pdf-dialogue.cjs`. Đỏ khi thiếu bộ nhận diện, xanh khi xác định đúng người nói, ngắt cảnh và đánh dấu trường hợp mơ hồ.
- `pnpm typecheck && pnpm lint && pnpm test && pnpm build && git diff --check`. Chrome so 24 đáp án tổng hợp.
- SHA, số dòng và kết quả · ___

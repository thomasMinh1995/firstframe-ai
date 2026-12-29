Refs #894

## P07 · Đọc phim dài từ snapshot server

- feat/screenplay-long-read → dev tại 2d789b372c18815df50ae5dcf0d0a619f51591db. Dự toán 180–340 dòng.
- Backend cách ly · `PYTHON_DOTENV_DISABLED=1 python -m pytest -q tests/test_long_screenplay_read.py`. Đỏ khi không đọc được dự án có trên 60 cảnh. Xanh khi đọc dài đúng nguồn và v1 vẫn giữ giới hạn cũ.
- `pnpm typecheck && pnpm lint && pnpm test && pnpm build && git diff --check`.
- SHA, số dòng và kết quả · ___

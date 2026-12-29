Refs #894

## P06 · Đo ngân sách dữ liệu phim dài

- feat/screenplay-long-budget → dev tại 2f2cdc1801d9dcc0638ddbef9770eb87234f2934, dự toán 190–330 dòng.
- Trong backend cách ly · `PYTHON_DOTENV_DISABLED=1 python -m pytest -q tests/test_long_screenplay_budget.py` và `python -m scripts.long_screenplay_budget`. Mốc dung lượng không áp RED/GREEN. Kiểm công cụ từ thiếu module tới đo byte, SQLite tạm và lịch sử.
- `pnpm typecheck && pnpm lint && pnpm test && pnpm build && git diff --check`.
- SHA, số dòng và kết quả · ___

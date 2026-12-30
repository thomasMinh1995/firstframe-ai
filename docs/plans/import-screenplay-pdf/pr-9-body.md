Refs #894

## P09 · Lưu và xuất cảnh cuối của phim dài

- feat/screenplay-long-edit → dev, nền b07ef7905efa987cd8899b764fc2da8008c9e86a. Dự toán 210–380 dòng.
- `PYTHON_DOTENV_DISABLED=1 python -m pytest -q tests/test_long_screenplay_edit.py` trong backend cách ly. Đỏ khi PUT bị 422, xanh khi sửa được cảnh 101, v1 nguyên vẹn và xuất đúng bản.
- `pnpm typecheck && pnpm lint && pnpm test && pnpm build && git diff --check`
- SHA, số dòng và kết quả · ___

Refs #894

## P11 · Dựng lại bản duyệt PDF

- feat/pdf-import-validate → dev, nền c2d8876614abef42e7da780ceacf95a021be6bb3. Dự toán 300–460 dòng.
- Kiểm từng trang, khoảng dòng, sửa tay và bản xem trước trước khi tạo dự án. Sửa trim dùng chung với v1.
- pytest -q tests/test_pdf_validation.py tests/test_screenplay_import*.py
- `pnpm typecheck && pnpm lint && pnpm test && pnpm build && git diff --check`
- SHA, số dòng và kết quả · ___

Refs #894

## P12 · Ghi PDF sau xác nhận

- feat/pdf-import-commit → dev, nền 2c95e954553734653ce37b5a96bbf2b7274c653f. Dự toán 300–460 dòng.
- Hai cờ độc lập, dữ liệu trang và sửa tay lưu trong cùng giao dịch với v1, kiểm đọc khi tắt cờ và cách ly tài khoản.
- pytest -q tests/test_pdf_api.py và bộ backend.
- `pnpm typecheck && pnpm lint && pnpm test && pnpm build && git diff --check`
- SHA, số dòng và kết quả · ___

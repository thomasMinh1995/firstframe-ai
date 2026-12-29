Refs #874

## [Import 7/13] Ghi dự án và nguồn nhập trong cùng giao dịch SQLite

- feat/import-store → dev, nền 27ebf859c95198e7ef9dac4ccbb588512860c9a7. Dự toán 220–360 dòng.
- Đỏ → xanh trên checkout cách ly · `python -m pytest -q tests/test_screenplay_import*.py tests/test_project_ownership.py`. Thiếu kho nhập → ghi nguyên tử, phân quyền, chống trùng khi gửi đồng thời.
- Kiểm frontend · `pnpm typecheck && pnpm lint && pnpm test && pnpm build && git diff --check`.
- Số dòng, kết quả và phạm vi nghiệm thu · ___
- Không gọi AI hoặc bật tính năng trên môi trường dùng chung.

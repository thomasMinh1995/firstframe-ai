Refs #874

## [Import 8/13] Mở API nhập có cờ kiểm soát và đọc nguồn theo chủ dự án

- feat/import-api → dev, nền 192742637c2026ab5f3e0a814ae3b19a865b60f6. Dự toán 220–340 dòng.
- Đỏ → xanh trên checkout cách ly · `python -m pytest -q tests/test_screenplay_import*.py tests/test_project_ownership.py`. 404 khi chưa có route → 201 lần đầu, 200 khi gửi lại, lỗi an toàn và quyền tách biệt.
- Kiểm frontend · `pnpm typecheck && pnpm lint && pnpm test && pnpm build && git diff --check`.
- Số dòng, kết quả và phạm vi nghiệm thu · ___
- Không gọi AI hoặc bật tính năng trên môi trường dùng chung.

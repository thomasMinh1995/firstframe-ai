Refs #874

## [Import 1/13] Chốt cấu trúc bản duyệt và mẫu nhập kịch bản Việt, Anh

- feat/import-contract → dev, nền dc1368856797c3c6d7481a3852bcaaedd2c237b4. Dự toán 435–490 dòng.
- Đỏ → xanh trên checkout cách ly · `python -m pytest -q tests/test_screenplay_import_contract.py`. Thiếu hợp đồng → nhận hai mẫu và từ chối dữ liệu sai trước khi xử lý.
- Kiểm frontend · `pnpm typecheck && pnpm lint && pnpm test && pnpm build && git diff --check`.
- Số dòng, kết quả và phạm vi nghiệm thu · ___
- Không gọi AI hoặc bật tính năng trên môi trường dùng chung.

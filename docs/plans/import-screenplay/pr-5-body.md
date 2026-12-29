Refs #874

## [Import 5/13] Đối chiếu bản duyệt với từng dòng gốc trước khi ghi

- feat/import-validate → dev, nền dd196e7a7c10cd9db81cdbb2cabb75f16e390ee1. Dự toán 270–380 dòng.
- Đỏ → xanh trên checkout cách ly · `python -m pytest -q tests/test_screenplay_import*.py`. Thiếu kiểm chứng → chặn mất dòng, trùng dòng, ký hiệu sai, sửa lén và giả nguồn.
- Kiểm frontend · `pnpm typecheck && pnpm lint && pnpm test && pnpm build && git diff --check`.
- Số dòng, kết quả và phạm vi nghiệm thu · ___
- Không gọi AI hoặc bật tính năng trên môi trường dùng chung.

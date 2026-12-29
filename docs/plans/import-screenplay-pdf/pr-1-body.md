Refs #894

## P01 · Bộ mẫu và phép đo nhập PDF

- feat/pdf-import-corpus → dev, nền 9eaeb0b72f8e009b3056bd621e5cae3f83701349. Dự toán cập nhật 420–490 dòng gồm plan.
- Backend cách ly · `PYTHON_DOTENV_DISABLED=1 python -m pytest -q tests/test_pdf_import_corpus.py`. Đỏ khi chưa có trình tạo và chấm mẫu, xanh khi bắt được sai lệch nội dung và cấu trúc.
- Frontend · `pnpm typecheck && pnpm lint && pnpm test && pnpm build && git diff --check`.
- SHA, số dòng, kết quả và giới hạn · ___
- Chỉ kiểm dữ liệu tổng hợp. Chưa bật PDF hay thay đổi ứng dụng.

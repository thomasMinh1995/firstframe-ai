Refs #894

## P10 · Hợp đồng PDF v2

- feat/pdf-import-contract → dev, nền 0c5b6a1f7e38cbf844a93a7a38306facf0c5af71. Dự toán 260–420 dòng.
- Giữ v1 riêng, chỉ nhận chữ, chỉ mục trang, sửa dòng đã duyệt và bản xem trước. Chưa mở tuyến ghi.
- pytest -q tests/test_pdf_contract.py và kiểm mẫu chung ở frontend.
- `pnpm typecheck && pnpm lint && pnpm test && pnpm build && git diff --check`
- SHA, số dòng và kết quả · ___

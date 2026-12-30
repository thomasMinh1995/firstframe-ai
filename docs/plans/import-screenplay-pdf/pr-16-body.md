Refs #894

## P16 · Xác nhận và mở v1 PDF

- feat/pdf-import-confirm → dev, nền 9d862947d4f7e8f0c6d87e542d51a5121d8faf27. Dự toán 280–440 dòng.
- Tạo dự án sau khi chốt bản duyệt, giữ ticket cùng tài khoản khi mất phản hồi, xem chữ nguồn theo trang. Dùng fixture tạm, không gửi tài liệu thật.
- Chrome tests/pdf-confirm.browser.cjs với ui_workspace_fixture.py và cờ PDF local.
- `pnpm typecheck && pnpm lint && pnpm test && pnpm build && git diff --check`
- SHA, số dòng và kết quả · ___

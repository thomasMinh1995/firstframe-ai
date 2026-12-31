Refs #894

## P30 · Báo chữ xoay khi đối chiếu PDF

- `fix/pdf-rotated-page-preview` → `dev`, nền `e13d91c3fd4547146e8d90837d1908917beb68dd`. Dự toán 80–170 dòng.
- Từ `frontend`, so `node tests/pdf-layout.cjs` và `node tests/pdf-import.browser.cjs` trước và sau sửa. Dùng Chrome, bộ mẫu `PDF_CASES` từ `scripts.pdf_import_corpus` và bản dựng QA bật hai cờ nhập. Kiểm chữ nghiêng vẫn đọc ngang, trang 2 xoay, hai trang xoay, chọn lại và hủy khi có bản nháp.
- Chạy `pnpm typecheck && pnpm lint && pnpm test && pnpm build && git diff --check`. Kiểm VI/EN ở 320, 390, 1440 px và hai quyết định thứ tự trong `MIX-2`.
- Head, diff, môi trường và kết quả trước/sau · ___
- Đối chứng, giới hạn và bước tiếp · ___

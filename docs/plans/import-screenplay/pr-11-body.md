Refs #874

## [Import 11/13] Tạo dự án đã duyệt và phục hồi khi mất phản hồi

- feat/import-confirm → dev, nền 49716e8b83924fbd3b65ef34eca2085947a86d61. Dự toán 310–460 dòng.
- Đỏ → xanh trên checkout cách ly · `node tests/screenplay-import.browser.cjs`. Thiếu nút chốt → xác nhận một lần, tra cứu sau F5, mở cảnh đầu
- Kiểm frontend · `pnpm typecheck && pnpm lint && pnpm test && pnpm build && git diff --check`.
- Số dòng, kết quả và phạm vi nghiệm thu · ___
- Không gọi AI hoặc bật tính năng trên môi trường dùng chung.

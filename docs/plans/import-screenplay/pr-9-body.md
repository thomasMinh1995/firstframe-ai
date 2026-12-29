Refs #874

## [Import 9/13] Thêm cửa sổ nhập văn bản và tệp UTF-8 trong Workspace

- feat/import-entry → dev, nền 0bba46a71cb7cced82dbdf45bc2e552069cd8c88. Dự toán 300–440 dòng.
- Đỏ → xanh trên checkout cách ly · `node tests/screenplay-import.browser.cjs`. Chưa có nút nhập → dán, đọc tệp, cảnh báo và hủy trước khi ghi.
- Kiểm frontend · `pnpm typecheck && pnpm lint && pnpm test && pnpm build && git diff --check`.
- Số dòng, kết quả và phạm vi nghiệm thu · ___
- Không gọi AI hoặc bật tính năng trên môi trường dùng chung.

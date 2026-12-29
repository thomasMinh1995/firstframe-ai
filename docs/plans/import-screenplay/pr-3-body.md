Refs #874

## [Import 3/13] Nhận diện Fountain và giữ lại các dòng cần tác giả phân loại

- feat/import-fountain → dev, nền 7df8a9a4cde42a29a8f15ae43612ab16fa114c22. Dự toán 150–290 dòng.
- Đỏ → xanh trên checkout cách ly · `pnpm test`. Dấu ép bị hiểu là văn bản → phân loại và giữ nguyên nguồn kể cả cú pháp chưa hỗ trợ.
- Kiểm frontend · `pnpm typecheck && pnpm lint && pnpm test && pnpm build && git diff --check`.
- Số dòng, kết quả và phạm vi nghiệm thu · ___
- Không gọi AI hoặc bật tính năng trên môi trường dùng chung.

Refs #874

## [Import 2/13] Nhận diện tiêu đề cảnh, hành động và lời thoại Việt/Anh

- feat/import-text-parser → dev, nền ac8edad12f0e6107e2347bd5961257f48074b467. Dự toán 260–380 dòng.
- Đỏ → xanh trên checkout cách ly · `pnpm test`. Thiếu bộ phân tích → đúng hai mẫu hợp đồng, giữ dòng và báo trường hợp mơ hồ.
- Kiểm frontend · `pnpm typecheck && pnpm lint && pnpm test && pnpm build && git diff --check`.
- Số dòng, kết quả và phạm vi nghiệm thu · ___
- Không gọi AI hoặc bật tính năng trên môi trường dùng chung.

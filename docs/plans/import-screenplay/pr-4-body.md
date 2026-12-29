Refs #874

## [Import 4/13] Cho sửa phân loại theo dòng, hoàn tác và khóa bản xem trước

- feat/import-review-state → dev, nền df46c0a3507461c9f1b9abc2f0f3ef2a474dd479. Dự toán 340–480 dòng.
- Đỏ → xanh trên checkout cách ly · `pnpm test`. Thiếu trạng thái duyệt → xác nhận đúng hai mẫu, chặn nguồn mơ hồ, sửa sau duyệt và vượt giới hạn.
- Kiểm frontend · `pnpm typecheck && pnpm lint && pnpm test && pnpm build && git diff --check`.
- Số dòng, kết quả và phạm vi nghiệm thu · ___
- Không gọi AI hoặc bật tính năng trên môi trường dùng chung.

Refs #894

## P13 · Chọn và đối chiếu PDF

- feat/pdf-import-picker → dev, nền e74adba6a85a2e657cd487d298d598255113167e. Dự toán 280–440 dòng.
- Dùng hộp Nhập kịch bản và màu hiện có, chọn PDF riêng để giữ nguyên nội dung đã dán. Dùng dữ liệu kiểm thử P01 và dự án mẫu onboarding. Hủy, thử lại, so sánh VNI trước khi duyệt.
- Chrome tests/pdf-import.browser.cjs với hai cờ build bật.
- `pnpm typecheck && pnpm lint && pnpm test && pnpm build && git diff --check`
- SHA, số dòng và kết quả · ___

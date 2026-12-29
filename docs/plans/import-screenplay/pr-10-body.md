Refs #874

## [Import 10/13] Đối chiếu nguồn và sửa cấu trúc trước khi chốt

- feat/import-review → dev, nền 7fae84cdca3ebe1617afacde20a5dfb3f6c7a39f. Dự toán 330–465 dòng.
- Đỏ → xanh trên checkout cách ly · `node tests/screenplay-import.browser.cjs`. Thiếu đối chiếu → chọn hai chiều, sửa thoại, thao tác bàn phím và tách gộp
- Kiểm frontend · `pnpm typecheck && pnpm lint && pnpm test && pnpm build && git diff --check`.
- Số dòng, kết quả và phạm vi nghiệm thu · ___
- Không gọi AI hoặc bật tính năng trên môi trường dùng chung.

Refs #874

## [Import 12/13] Xem nguyên văn, chọn bản nhập trong lịch sử và khi xuất PDF

- feat/import-history → dev, nền 82832309ca7f7c7ae0874eed3d66c06e52881fe4. Dự toán 260–440 dòng.
- Đỏ → xanh trên checkout cách ly · `node tests/screenplay-import.browser.cjs`. Thiếu bản gốc → xem nguồn, sửa, chọn PDF và khôi phục v1
- Kiểm frontend · `pnpm typecheck && pnpm lint && pnpm test && pnpm build && git diff --check`.
- Số dòng, kết quả và phạm vi nghiệm thu · ___
- Không gọi AI hoặc bật tính năng trên môi trường dùng chung.

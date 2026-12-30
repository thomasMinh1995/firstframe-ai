Refs #894

## P26 · Đọc bản tạm và duyệt nguồn

- `feat/pdf-draft-preview` → dev, nền `af167c688114e2441702bf61f2a6d07a7cdf2957`, dự toán 260–450 dòng. [Tiêu chí và phép đo](docs/plans/import-screenplay-pdf/p19-p28.md).
- Đỏ trên P23 tại `839a65bbd3308bae1e9f3ceeb96de45e230c7b8f` khi chạy `pdf-review.cjs` và `node tests/pdf-import.browser.cjs`. Chưa tách lỗi chặn, chưa đọc được bản tạm khi còn cảnh báo. Kiểm lại cùng kỳ vọng sau sửa.
- Kiểm `pnpm typecheck && pnpm lint && pnpm test && pnpm build && git diff --check` và pytest PDF, screenplay_import. Chrome với mẫu P19, phim tổng hợp 115 trang và SQLite tạm. Kiểm hai giao diện, 320, 390, 1440 px, bàn phím, IME, hủy, focus và độ tương phản.
- Kiểm A–E đến bước duyệt cục bộ. Tách số dòng khỏi số quyết định. Không gửi bản thảo, không gọi AI, không đổi API.
- Dừng và hoàn tác PR khi cho gửi bản tạm, duyệt nhầm ngoại lệ hay có sai lệch sau lưu. Kiểm lại nội dung gốc, quyết định từng dòng và phiên bản mở lại.
- Head, diff và kết quả · ___

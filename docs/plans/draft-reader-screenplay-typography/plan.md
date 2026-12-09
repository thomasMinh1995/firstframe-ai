# P3 · Thống nhất cách trình bày kịch bản trong Đọc nháp và Đọc & xuất

- Loại `fix`. Theo dõi tại [issue 259](https://github.com/thomasMinh1995/firstframe-ai/issues/259).
- Nhánh `fix/draft-reader-screenplay-typography` từ `origin/dev` tại `7746763bd5a0d56b8cf24e632f46a0acad0ed703`. PR độc lập vào `dev`. Dự toán 80–180 dòng thêm và xóa, tối đa 499.
- Mục 8/8 của đợt rà Workspace theo ý đồ tác giả. Có thể kiểm thử và review trên dev hiện tại. Dùng [mẫu thân PR](pr-1-body.md).

## Hiện trạng và nghiệm thu

Đọc nháp dạng thẻ có kiểu chữ và căn tên người nói khác với trình đọc kịch bản đã lưu.

Dùng một cách trình bày tiêu đề cảnh, người nói và lời thoại trong hai trình đọc. Giữ dấu, dòng, thứ tự và nội dung tác giả. Phần tự chỉnh nháp vẫn dùng được.

## Kiểm thử

1. RED tại SHA nền với `node tests/draft-reader-screenplay-typography.browser.cjs`. Fixture SQLite tạm và Chrome ở 320×900, 390×900, 1440×900. Ca kiểm chờ đúng dự án trước khi thao tác.
2. GREEN sau khi sửa hành vi với cùng lệnh và cùng kỳ vọng. Rà cách trình bày theo [DESIGN.md](../../../DESIGN.md).
3. Chạy `pnpm typecheck && pnpm lint && pnpm test && pnpm build && git diff --check` cùng bộ browser mobile và các bộ có liên quan. Kiểm toàn bộ diff cho giới hạn dòng.
4. Tự review diff trên GitHub, theo dõi toàn bộ check áp dụng trên đúng SHA head.

## Kết quả kiểm thử

- RED tại `7746763` với cùng ca trình duyệt. Draft scenes must reuse the screenplay heading typography.
- GREEN trên Chrome với SQLite QA tạm ở 320×900, 390×900 và 1440×900.
- Qua chuỗi `pnpm typecheck && pnpm lint && pnpm test && pnpm build && git diff --check`, gồm 31 bộ test frontend. Bộ browser mobile qua 46/46 ca.

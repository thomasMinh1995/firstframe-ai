# P2 · Giữ tên dự án hiện hành trong thanh Workspace trên mobile

- Loại `feat`. Theo dõi tại [issue 256](https://github.com/thomasMinh1995/firstframe-ai/issues/256).
- Nhánh `feat/mobile-workspace-project-context` từ `origin/dev` tại `7746763bd5a0d56b8cf24e632f46a0acad0ed703`. PR độc lập vào `dev`. Dự toán 90–190 dòng thêm và xóa, tối đa 499.
- Mục 5/8 của đợt rà Workspace theo ý đồ tác giả. Có thể kiểm thử và review trên dev hiện tại. Dùng [mẫu thân PR](pr-1-body.md).

## Hiện trạng và nghiệm thu

Sau khi cuộn sâu, thanh lưu mobile chỉ hiện tên bước và trạng thái lưu. Người viết mất dấu dự án đang mở.

Hiện tên rút gọn của dự án khi cuộn sâu. Người viết có thể đọc tên đầy đủ. Đổi dự án cập nhật tên ngay khi dự án mới được nạp. Giữ ô ý tưởng dự án mới nằm trọn ở 320×900.

## Kiểm thử

1. RED tại SHA nền với `node tests/mobile-workspace-project-context.browser.cjs`. Fixture SQLite tạm và Chrome ở 320×900, 390×900, 1440×900. Ca kiểm chờ đúng dự án trước khi thao tác.
2. GREEN sau khi sửa hành vi với cùng lệnh và cùng kỳ vọng. Rà cách trình bày theo [DESIGN.md](../../../DESIGN.md).
3. Chạy `pnpm typecheck && pnpm lint && pnpm test && pnpm build && git diff --check` cùng bộ browser mobile và các bộ có liên quan. Kiểm toàn bộ diff cho giới hạn dòng.
4. Tự review diff trên GitHub, theo dõi toàn bộ check áp dụng trên đúng SHA head.

## Kết quả kiểm thử

- RED tại `7746763` với cùng ca trình duyệt. Mobile must show the current project in its persistent toolbar.
- GREEN trên Chrome với SQLite QA tạm ở 320×900, 390×900 và 1440×900.
- Qua chuỗi `pnpm typecheck && pnpm lint && pnpm test && pnpm build && git diff --check`, gồm 31 bộ test frontend. Bộ browser mobile qua 46/46 ca.

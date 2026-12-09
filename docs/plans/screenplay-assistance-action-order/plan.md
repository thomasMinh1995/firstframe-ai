# P3 · Đưa thao tác góp ý hoặc tạo phương án lên đầu bảng hỗ trợ

- Loại `fix`. Theo dõi tại [issue 258](https://github.com/thomasMinh1995/firstframe-ai/issues/258).
- Nhánh `fix/screenplay-assistance-action-order` từ `origin/dev` tại `7746763bd5a0d56b8cf24e632f46a0acad0ed703`. PR độc lập vào `dev`. Dự toán 100–210 dòng thêm và xóa, tối đa 499.
- Mục 7/8 của đợt rà Workspace theo ý đồ tác giả. Có thể kiểm thử và review trên dev hiện tại. Dùng [mẫu thân PR](pr-1-body.md).

## Hiện trạng và nghiệm thu

Khi mở Dàn cảnh & góp ý, phần nguồn và lời giải thích về ảnh che thao tác Nhận góp ý ở dưới màn hình.

Mở bảng ở thao tác người viết chọn. Cho thấy Nhận góp ý ở đầu luồng góp ý và phạm vi trước nút tạo phương án ở luồng sửa. Nguồn và ảnh mở được khi cần. Thao tác mở bảng không gọi AI.

## Kiểm thử

1. RED tại SHA nền với `node tests/screenplay-assistance-action-order.browser.cjs`. Fixture SQLite tạm và Chrome ở 320×900, 390×900, 1440×900. Ca kiểm chờ đúng dự án trước khi thao tác.
2. GREEN sau khi sửa hành vi với cùng lệnh và cùng kỳ vọng. Rà cách trình bày theo [DESIGN.md](../../../DESIGN.md).
3. Chạy `pnpm typecheck && pnpm lint && pnpm test && pnpm build && git diff --check` cùng bộ browser mobile và các bộ có liên quan. Kiểm toàn bộ diff cho giới hạn dòng.
4. Tự review diff trên GitHub, theo dõi toàn bộ check áp dụng trên đúng SHA head.

## Kết quả kiểm thử

- RED tại `7746763` với cùng ca trình duyệt. Source must not occupy the first feedback view.
- GREEN trên Chrome với SQLite QA tạm ở 320×900, 390×900 và 1440×900.
- Qua chuỗi `pnpm typecheck && pnpm lint && pnpm test && pnpm build && git diff --check`, gồm 31 bộ test frontend. Bộ browser mobile qua 46/46 ca.

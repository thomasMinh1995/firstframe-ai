# P2 · Hiện cảnh, đoạn và bản nguồn khi góp ý hoặc xem trước phương án

- Loại `feat`. Theo dõi tại [issue 257](https://github.com/thomasMinh1995/firstframe-ai/issues/257).
- Nhánh `feat/screenplay-assistance-source-context` từ `origin/dev` tại `7746763bd5a0d56b8cf24e632f46a0acad0ed703`. PR độc lập vào `dev`. Dự toán 95–200 dòng thêm và xóa, tối đa 499.
- Mục 6/8 của đợt rà Workspace theo ý đồ tác giả. Có thể kiểm thử và review trên dev hiện tại. Dùng [mẫu thân PR](pr-1-body.md).

## Hiện trạng và nghiệm thu

Bảng hỗ trợ không nêu rõ cảnh và bản nguồn ngay đầu. Khi xem góp ý cũ, người viết phải tìm bản trước trong nội dung.

Hiện số và tên cảnh cùng phiên bản đang viết ở đầu bảng. Hiện đoạn hoặc phạm vi và bản nguồn đã lưu khi xem phương án. Dấu hiệu nguồn cũ hoặc đã đổi nằm cạnh thông tin phiên bản.

## Kiểm thử

1. RED tại SHA nền với `node tests/screenplay-assistance-source-context.browser.cjs`. Fixture SQLite tạm và Chrome ở 320×900, 390×900, 1440×900. Ca kiểm chờ đúng dự án trước khi thao tác.
2. GREEN sau khi sửa hành vi với cùng lệnh và cùng kỳ vọng. Rà cách trình bày theo [DESIGN.md](../../../DESIGN.md).
3. Chạy `pnpm typecheck && pnpm lint && pnpm test && pnpm build && git diff --check` cùng bộ browser mobile và các bộ có liên quan. Kiểm toàn bộ diff cho giới hạn dòng.
4. Tự review diff trên GitHub, theo dõi toàn bộ check áp dụng trên đúng SHA head.

## Kết quả kiểm thử

- RED tại `7746763` với cùng ca trình duyệt. The support panel must name the scene and working version up front.
- GREEN trên Chrome với SQLite QA tạm ở 320×900, 390×900 và 1440×900.
- Qua chuỗi `pnpm typecheck && pnpm lint && pnpm test && pnpm build && git diff --check`, gồm 31 bộ test frontend. Bộ browser mobile qua 46/46 ca.

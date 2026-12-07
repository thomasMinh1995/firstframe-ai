# P1 · Cho tác giả chọn dùng Story plan đầu tiên

- Loại `feat`. Theo dõi tại [issue 253](https://github.com/thomasMinh1995/firstframe-ai/issues/253).
- Nhánh `feat/first-story-plan-adoption` từ `origin/dev` tại `7746763bd5a0d56b8cf24e632f46a0acad0ed703`. PR độc lập vào `dev`. Dự toán 220–460 dòng thêm và xóa, tối đa 499.
- Mục 2/8 của đợt rà Workspace theo ý đồ tác giả. Có thể kiểm thử và review trên dev hiện tại. Dùng [mẫu thân PR](pr-1-body.md).

## Hiện trạng và nghiệm thu

Lượt tạo Story plan đầu tiên trở thành bản đang viết trước khi tác giả đọc và quyết định. Lượt tạo tiếp theo được giữ riêng.

Giữ lần tạo đầu làm đề xuất có thể đọc lại. Hiện Ý đồ của bạn, các lựa chọn đã quyết và phần còn mở cạnh đề xuất. Chỉ đặt làm Story plan đang viết sau khi bấm Dùng khung này. Giữ cách đọc và nhận các bản đề xuất đã có.

## Kiểm thử

1. RED tại SHA nền với `node tests/first-story-plan-adoption.browser.cjs`. Fixture SQLite tạm và Chrome ở 320×900, 390×900, 1440×900. Ca kiểm chờ đúng dự án trước khi thao tác.
2. GREEN sau khi sửa hành vi với cùng lệnh và cùng kỳ vọng. Rà cách trình bày theo [DESIGN.md](../../../DESIGN.md).
3. Chạy `pnpm typecheck && pnpm lint && pnpm test && pnpm build && git diff --check` cùng bộ browser mobile và các bộ có liên quan. Kiểm toàn bộ diff cho giới hạn dòng.
4. Tự review diff trên GitHub, theo dõi toàn bộ check áp dụng trên đúng SHA head.

## Kết quả kiểm thử

- RED tại `7746763` với cùng ca trình duyệt. The first AI plan must remain separate until the author accepts it.
- GREEN trên Chrome với SQLite QA tạm ở 320×900, 390×900 và 1440×900.
- Qua chuỗi `pnpm typecheck && pnpm lint && pnpm test && pnpm build && git diff --check`, gồm 31 bộ test frontend. Bộ browser mobile qua 46/46 ca. Backend qua 89 test liên quan.
- Ca mở lại trong lúc còn góp ý xác nhận trạng thái đang chạy, khóa thao tác nhận và có thể đọc lại góp ý đã lưu bằng yêu cầu chỉ đọc.

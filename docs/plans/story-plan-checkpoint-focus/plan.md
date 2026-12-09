# P2 · Giữ tiêu điểm nhìn thấy khi có bản đọc sớm Story plan

- Loại `fix`. Theo dõi tại [issue 254](https://github.com/thomasMinh1995/firstframe-ai/issues/254).
- Nhánh `fix/story-plan-checkpoint-focus` từ `origin/dev` tại `7746763bd5a0d56b8cf24e632f46a0acad0ed703`. PR độc lập vào `dev`. Dự toán 90–190 dòng thêm và xóa, tối đa 499.
- Mục 3/8 của đợt rà Workspace theo ý đồ tác giả. Có thể kiểm thử và review trên dev hiện tại. Dùng [mẫu thân PR](pr-1-body.md).

## Hiện trạng và nghiệm thu

Bản đọc sớm được chèn trong lúc AI đang góp ý. Tiêu điểm tiến trình bị đẩy ra khỏi viewport ở cả ba kích thước.

Khi bản đọc sớm xuất hiện, giữ điểm đọc hay tiêu điểm mà tác giả đang dùng hoặc đưa tiêu điểm tiến trình sang bản đọc sớm nhìn thấy. Xem tiến độ vẫn dẫn tới đúng vùng hiển thị.

## Kiểm thử

1. RED tại SHA nền với `node tests/story-plan-checkpoint-focus.browser.cjs`. Fixture SQLite tạm và Chrome ở 320×900, 390×900, 1440×900. Ca kiểm chờ đúng dự án trước khi thao tác.
2. GREEN sau khi sửa hành vi với cùng lệnh và cùng kỳ vọng. Rà cách trình bày theo [DESIGN.md](../../../DESIGN.md).
3. Chạy `pnpm typecheck && pnpm lint && pnpm test && pnpm build && git diff --check` cùng bộ browser mobile và các bộ có liên quan. Kiểm toàn bộ diff cho giới hạn dòng.
4. Tự review diff trên GitHub, theo dõi toàn bộ check áp dụng trên đúng SHA head.

## Kết quả kiểm thử

- RED tại `7746763` với cùng ca trình duyệt. The first reading checkpoint must leave keyboard focus on screen.
- GREEN trên Chrome với SQLite QA tạm ở 320×900, 390×900 và 1440×900.
- Qua chuỗi `pnpm typecheck && pnpm lint && pnpm test && pnpm build && git diff --check`, gồm 31 bộ test frontend. Bộ browser mobile qua 46/46 ca.

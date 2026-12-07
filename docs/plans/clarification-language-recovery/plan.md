# P1 · Mở thẳng ô chọn ngôn ngữ khi Làm rõ bị chặn

- Loại `fix`. Theo dõi tại [issue 252](https://github.com/thomasMinh1995/firstframe-ai/issues/252).
- Nhánh `fix/clarification-language-recovery` từ `origin/dev` tại `7746763bd5a0d56b8cf24e632f46a0acad0ed703`. PR độc lập vào `dev`. Dự toán 100–200 dòng thêm và xóa, tối đa 499.
- Mục 1/8 của đợt rà Workspace theo ý đồ tác giả. Có thể kiểm thử và review trên dev hiện tại. Dùng [mẫu thân PR](pr-1-body.md).

## Hiện trạng và nghiệm thu

Đầu vào tiếng Việt không được nhận diện chắc chắn. FirstFrame đưa tác giả tới Làm rõ nhưng ô chọn ngôn ngữ nằm trong mục thu gọn ở Chất liệu.

Đặt nút Chọn ngôn ngữ đầu ra cạnh lỗi đúng loại. Nút mở Tên dự án và ngôn ngữ ở Chất liệu, đưa tiêu điểm nhìn thấy vào ô chọn và giữ nguyên ý tưởng. Chọn tiếng Việt rồi chủ động chạy lại sẽ mở Làm rõ.

## Kiểm thử

1. RED tại SHA nền với `node tests/clarification-language-recovery.browser.cjs`. Fixture SQLite tạm và Chrome ở 320×900, 390×900, 1440×900. Ca kiểm chờ đúng dự án trước khi thao tác.
2. GREEN sau khi sửa hành vi với cùng lệnh và cùng kỳ vọng. Rà cách trình bày theo [DESIGN.md](../../../DESIGN.md).
3. Chạy `pnpm typecheck && pnpm lint && pnpm test && pnpm build && git diff --check` cùng bộ browser mobile và các bộ có liên quan. Kiểm toàn bộ diff cho giới hạn dòng.
4. Tự review diff trên GitHub, theo dõi toàn bộ check áp dụng trên đúng SHA head.

## Kết quả kiểm thử

- RED tại `7746763` với cùng ca trình duyệt. A language selection error must offer direct recovery.
- GREEN trên Chrome với SQLite QA tạm ở 320×900, 390×900 và 1440×900.
- Qua chuỗi `pnpm typecheck && pnpm lint && pnpm test && pnpm build && git diff --check`, gồm 31 bộ test frontend. Bộ browser mobile qua 46/46 ca. Backend qua 62 test liên quan.
- Lượt CI đầu tiên cho thấy bộ screenplay context cần trạng thái fixture ban đầu. Ca ngôn ngữ chạy sau bộ browser cũ để giữ đúng thứ tự kiểm thử.

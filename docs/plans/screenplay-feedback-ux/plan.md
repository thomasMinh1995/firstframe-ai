# Fix — Làm rõ cách trình bày góp ý AI theo cảnh

- Nhánh `fix/screenplay-feedback-ux`, base `dev`, baseline `25a2574d7e2f90ecae9827e74af626b2977a6b5c` sau PR #165.
- Issue [#166](https://github.com/thomasMinh1995/firstframe-ai/issues/166). Một PR độc lập, dự toán 140–260 dòng thêm + xóa. Thân PR dùng [pr-1-body.md](pr-1-body.md).
- Phạm vi là thẻ góp ý có bằng chứng trong **Viết & sửa**. Dùng dữ liệu góp ý và các thao tác đã có. Luồng đối chiếu để nhận phương án sửa thuộc task 4.

## Nghiệm thu

1. Mỗi góp ý có bốn mục theo thứ tự **Nhận xét**, **Trích dẫn**, **Tác động có thể có** và **Hướng xử lý**. Trích dẫn giữ nguyên nội dung, người nói và nguồn.
2. Hướng xử lý hiện gợi ý đã lưu nếu có. Khi gợi ý trống, chỉ dẫn dùng thao tác có thật phù hợp với trạng thái góp ý. Tác giả có thể tự sửa hoặc yêu cầu phương án đúng phạm vi.
3. Góp ý cũ vẫn mở được trích dẫn đã giữ. Góp ý thiếu căn cứ có cảnh báo ngay cạnh trích dẫn. Cả hai trường hợp giữ các điều kiện hiện hành cho điều hướng vào bản đang viết và tạo phương án.
4. Mở nguồn và đọc góp ý giữ nội dung đang soạn. Các nhóm nội dung vừa màn hình 320 px và 390 px.

## Kiểm chứng

- Dùng SQLite tạm và provider giả của fixture QA. RED trên `dev` bằng `pnpm test:browser:screenplay-mobile`. Ca mới phải thất bại vì góp ý chưa có bốn mục phân biệt. Kỳ vọng các ca cũ giữ nguyên.
- GREEN cùng ca. Đối chiếu nhận xét, trích dẫn và tác động với góp ý đã lưu. Kiểm trường hợp gợi ý trống và góp ý thuộc nguồn cũ, gồm liên kết đọc nguồn và điều kiện tạo phương án.
- Chạy `pnpm typecheck && pnpm lint && pnpm test && pnpm build && git diff --check` trong `frontend/`. Đối chiếu diff đã commit và tổng dòng với giới hạn PR.

### Kết quả trên dữ liệu QA

- RED tại `25a2574`: 18 ca hiện có qua. Ca `cau-truc-gop-y` đỏ ở cả hai kích thước vì không thấy bốn tiêu đề theo thứ tự đọc.
- GREEN: 20/20 ca browser qua. Ca mới kiểm đúng thứ tự, nội dung nhận xét, người nói, lời thoại và tác động so với bản đã lưu. Ca cũng kiểm hướng xử lý khi gợi ý trống và đọc nguồn cũ mà không ghi vào dự án.
- Typecheck, lint, 31 bộ test frontend, production build và `git diff --check` đạt trong checkout cách ly.

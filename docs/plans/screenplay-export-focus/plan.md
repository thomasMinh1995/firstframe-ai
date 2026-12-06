# Fix · Giữ tiêu điểm Đọc & xuất trong vùng nhìn thấy

- Nhánh `fix/screenplay-export-focus` từ `dev` tại `40e17045f435451012914346b8d3425b03e9f16d`.
- Issue [#184](https://github.com/thomasMinh1995/firstframe-ai/issues/184). Một PR vào `dev`, dự toán 120–180 dòng thêm và xóa. Dùng [mẫu thân PR](pr-1-body.md).
- Dựa trên hướng dẫn bàn phím và chọn phiên bản trong [DESIGN.md](../../../DESIGN.md).

## Nghiệm thu

1. Từ nút **Đọc & xuất PDF** trong Viết & sửa hoặc bước **Đọc & xuất** ở thanh điều hướng, đưa tiêu điểm đến tiêu đề khi vùng đọc đã ổn định. Thanh lưu không che tiêu đề hay bộ chọn phiên bản.
2. Ở 1440 × 900 px, dùng Enter để mở từng đường. Sau một lần Tab, kiểm tiêu điểm ở ô **Bản để đọc và đối chiếu** và ô chọn nằm trong vùng nhìn thấy. Kiểm cả lúc mở tùy chọn bản lưu.
3. Ở 320 × 900 và 390 × 900 px, kiểm tiêu điểm rồi đổi phiên bản, đọc và tải lại PDF bằng luồng hiện có.

## Trình tự

1. Thêm ca hồi quy vào `screenplay-context.browser.cjs` và kiểm tiêu điểm trong ca đổi phiên bản mobile. Chạy bản production baseline với SQLite tạm. Ca desktop phải đỏ khi tiêu đề hoặc ô chọn bị khuất.
2. Dùng chung cách mở bước Đọc & xuất. Cuộn sau khi thanh công cụ đổi bố cục và tính khoảng trống theo thanh lưu đang ghim.
3. Chạy lại ca desktop và `pnpm test:browser:screenplay-mobile` với fixture QA mới. Chạy `pnpm typecheck && pnpm lint && pnpm test && pnpm build && git diff --check`. Kiểm diff đã commit dưới 500 dòng và mở PR vào `dev`.

## Kết quả

- RED tại `40e1704`. Ca desktop thấy tiêu đề nhận tiêu điểm nhưng nằm một phần ngoài màn và bị thanh lưu che ở cả hai đường vào.
- GREEN ở 1440 × 900 px. Enter vào cả hai đường, kể cả lúc mở tùy chọn bản lưu. Tiêu đề nằm trong vùng nhìn thấy, Tab tới ô chọn không bị che. Điều hướng không ghi dự án.
- GREEN 36/36 ca mobile, gồm 18/18 tại 320 px và 18/18 tại 390 px. Ca phiên bản kiểm hai đường mở, tiêu điểm, đổi phiên bản và tải lại PDF đã chốt.
- Chuỗi kiểm tra frontend qua, gồm 31 suite. Fixture dùng SQLite tạm và chạy với dotenv tắt.

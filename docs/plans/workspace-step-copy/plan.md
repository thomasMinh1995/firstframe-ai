# Fix · Thống nhất tên bước và trạng thái lưu trong Workspace

- Mục 7 của đợt rà soát Workspace. Issue [#196](https://github.com/thomasMinh1995/firstframe-ai/issues/196).
- Nhánh `fix/workspace-step-copy` từ `dev` tại `85a9ddff94edc27f45141598af0639a1b8430928`. Một PR vào `dev`, dự kiến 170–300 dòng thêm và xóa, tối đa 499. Dùng [mẫu thân PR](pr-1-body.md).

## Phạm vi và nghiệm thu

1. Điều hướng, tiêu đề và hướng dẫn dùng chung sáu tên **Chất liệu**, **Làm rõ**, **Story plan**, **Dàn cảnh**, **Viết & sửa**, **Đọc & xuất**. Hướng dẫn thao tác gọi đúng nút **Tạo khung truyện**. Tên bước, nhãn hành động và tên của ảnh chụp bản đã lưu có vai trò riêng.
2. Thanh lưu hiện trạng thái chung của dự án. Bỏ các xác nhận lưu mặc định lặp trong trình viết và tiến trình. Trong lượt tạo nháp, hiện trạng thái bản riêng tại chỗ đang xem, kể cả khi mở trình đọc từ card.
3. Giữ cảnh báo sửa chưa lưu, xác nhận thao tác lưu, tên bản đang viết, thông tin phiên bản, trích dẫn và nội dung đối chiếu. Giữ đích và tiêu điểm khi đổi bước hoặc đóng ghi chú đã chọn.
4. Kiểm thử ở 320 px và 390 px với fixture SQLite tạm. Kiểm thêm hướng dẫn bảy bước và lưu nháp riêng.

## Trình tự

1. Thêm ca `ten-buoc-va-trang-thai-luu` và kiểm tra trạng thái lưu trong ca tạo nháp của bộ `pnpm test:browser:screenplay-mobile`. Chạy trên `dev` trước khi sửa. Kỳ vọng đỏ vì tiêu đề khác điều hướng và xác nhận lưu xuất hiện lặp.
2. Dùng chung nhãn bước và rút gọn các trạng thái. Các ca cũ vẫn kiểm cùng dữ liệu, thao tác và kết quả lưu. Khi vị trí hiển thị đổi, kiểm tại nơi trạng thái được trình bày.
3. Chạy lại ở 320 px và 390 px cùng `pnpm typecheck && pnpm lint && pnpm test && pnpm build && git diff --check`. Đối chiếu diff và mở PR vào `dev`.

## Kết quả kiểm thử

- RED trên `85a9ddf`. Ở cả hai độ rộng, sáu tiêu đề khác tên điều hướng, hai mục trong bộ chọn còn dùng tên khác và bốn dòng xác nhận lưu lặp. Khi mở bản nháp từ dạng thẻ, ca kiểm thấy hai dòng **Bản nháp riêng đã lưu**.
- GREEN với bản production, Chrome và fixture SQLite tạm. Bộ browser mobile qua 46/46 ca, 23 ca ở mỗi độ rộng. Ca mới đối chiếu đủ sáu tên bước, bộ chọn, tiêu điểm, hướng dẫn từ Dàn cảnh và trạng thái **Đã lưu** trên thanh lưu. Mở nháp từ dạng thẻ chỉ hiện một trạng thái lưu nháp riêng.
- Hướng dẫn bảy bước ở 1280 px và 390 px, tiêu điểm Đọc & xuất ở desktop, ngữ cảnh nguồn và kiểm thử lưu SQLite đều qua. Các kỳ vọng về lưu của ca cũ được xác nhận tại thanh lưu. Typecheck, lint, 31 bộ test frontend, build production và kiểm tra diff đều qua.

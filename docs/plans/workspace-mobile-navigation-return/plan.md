# Fix · Giữ Đổi bước và mở lại góp ý trên mobile

- Nhánh `fix/workspace-mobile-navigation-return` từ `dev` tại `9de92d31792665ddb5173d80a6de76125f05bb4c`.
- Issue [#188](https://github.com/thomasMinh1995/firstframe-ai/issues/188). Một PR vào `dev`, dự toán 190–300 dòng thêm và xóa. Dùng [mẫu thân PR](pr-1-body.md).

## Phạm vi và nghiệm thu

1. Giữ một nút Đổi bước, dùng chung vùng ghim với thanh lưu trên mobile. Khi đọc sâu, mở đủ sáu bước tại chỗ. Chọn bước sẽ thu danh sách và đưa tiêu điểm tới bước đã chọn. Kiểm lại bố cục dự án mới ở 320 × 900 px.
2. Từ ô Phần cần sửa, chọn Góp ý AI để mở bảng. Sau khi đóng, có thể chọn lại Góp ý AI ngay. Đóng bằng nút hoặc Escape trả tiêu điểm về ô chọn. Nếu mở bằng Dàn cảnh & góp ý, trả về nút đó.
3. Giữ luồng quay lại đúng đoạn kịch bản và nguồn. Điều hướng, mở và đóng bảng góp ý giữ nguyên bản đang viết.
4. Kiểm trực tiếp ở 320 px và 390 px bằng fixture SQLite tạm. Giữ cách trình bày và thao tác hiện có trên desktop.

## Trình tự

1. Thêm hai ca vào `pnpm test:browser:screenplay-mobile`. Chạy bản production baseline để thấy Đổi bước khuất khi cuộn sâu và ô chọn Góp ý AI không sẵn sàng để dùng lại.
2. Đặt điều hướng mobile cùng thanh lưu. Truyền điều khiển mở bảng vào luồng đóng và đặt lại lựa chọn khi dùng Góp ý AI trên mobile.
3. Chạy lại suite mobile, ca desktop liên quan và `pnpm typecheck && pnpm lint && pnpm test && pnpm build && git diff --check`. Kiểm diff đã commit dưới 500 dòng rồi mở PR vào `dev`.

## Kết quả kiểm thử

- RED trên `9de92d317`. Cả hai ca mới lỗi ở 320 px và 390 px. Đổi bước nằm ngoài màn hình khi cuộn sâu. Sau khi đóng Góp ý AI, ô chọn mất tiêu điểm và vẫn giữ lựa chọn Góp ý AI.
- GREEN với bản production và fixture SQLite tạm. 20/20 ca ở 320 px và 20/20 ca ở 390 px. Hai ca mới xử lý cuộn sâu, chọn bước bằng bàn phím, đóng bằng nút hoặc Escape, mở lại và kiểm tra không phát sinh ghi dữ liệu.
- Kiểm tra desktop ở 1440 px qua phần trả tiêu điểm khi đóng Góp ý AI và điều hướng bàn phím tới Đọc & xuất. Ca hoàn tác cảnh qua ở 1440 px, 320 px và 390 px.
- Typecheck, lint, 31 bộ test frontend, build production và kiểm tra khoảng trắng trong diff đều qua.

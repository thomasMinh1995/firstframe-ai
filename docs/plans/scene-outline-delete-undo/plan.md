# Fix · Đặt Hoàn tác cạnh cảnh vừa xóa

- Nhánh `fix/scene-outline-delete-undo` từ `dev` tại `a1c31c2e0ffabc43a95f3fd9673d1b9971f2f391`.
- Issue [#186](https://github.com/thomasMinh1995/firstframe-ai/issues/186). Một PR vào `dev`, dự toán 180–300 dòng thêm và xóa, tối đa 499. Dùng [mẫu thân PR](pr-1-body.md).

## Phạm vi và nghiệm thu

1. Đặt lời báo và nút Hoàn tác trước cảnh kế tiếp, sau cảnh liền trước khi xóa cảnh cuối, hoặc trong trạng thái danh sách rỗng nếu xóa cảnh duy nhất.
2. Sau khi xóa bằng Enter hoặc Space, tiêu điểm đến nút Hoàn tác trong vùng nhìn thấy. Khi hoàn tác thành công, tiêu điểm về thẻ cảnh được khôi phục. Giữ ID, thứ tự và nội dung của cảnh.
3. Giữ điều kiện bảo vệ khi tác giả đã sửa tiếp và các thao tác hoàn tác thêm cảnh, đổi thứ tự, dùng gợi ý. Giữ cách tự lưu, lưu thủ công và nhận nguồn hiện có.
4. Kiểm ở 1440 × 900 px, 320 × 900 px và 390 × 900 px bằng Chrome và fixture SQLite tạm.

## Trình tự

1. Thêm `node tests/scene-outline-undo.browser.cjs` với fixture QA. Chạy bản production trên baseline để xác nhận tiêu điểm rơi khỏi danh sách và nút Hoàn tác ở ngoài khu vực vừa xóa.
2. Đặt điều khiển theo vị trí cảnh và đưa tiêu điểm tới nút sau khi danh sách cập nhật. Dùng lại logic hoàn tác đã có.
3. Chạy lại ca hồi quy ở ba chiều rộng và `pnpm test:browser:screenplay-mobile`. Đưa ca mới vào job browser của workflow Checks. Chạy `pnpm typecheck && pnpm lint && pnpm test && pnpm build && git diff --check` rồi mở PR vào `dev`.

## Kết quả

- RED tại `a1c31c2`. Khi xóa cảnh đầu bằng bàn phím, tiêu điểm rơi về `body` ở cả ba kích thước. Nút Hoàn tác nằm dưới vùng nhìn thấy, cách đầu viewport khoảng 1.154 px ở desktop và hơn 2.000 px ở mobile.
- GREEN ở 1440 px, 320 px và 390 px cho cảnh đầu, giữa, cuối và cảnh duy nhất. Enter hoặc Space để xóa. Enter trên Hoàn tác khôi phục đúng cảnh, ID, thứ tự, nội dung và tiêu điểm. Ca desktop kiểm thêm chỉnh sửa được thực hiện sau khi xóa.
- GREEN 36/36 ca mobile trên fixture SQLite tạm. Chuỗi kiểm tra frontend qua, gồm 31 suite.

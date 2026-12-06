# Fix · Đọc nháp dạng thẻ theo thứ tự nội dung trước

- Mục P2 của đợt rà soát Workspace. Theo dõi tại [issue #202](https://github.com/thomasMinh1995/firstframe-ai/issues/202).
- Nhánh `fix/draft-reader-content-first` từ `dev` tại `821c79146364332c13b55181a2edd2881d7c89e2`. Một PR độc lập, dự kiến 145–200 dòng thêm và xóa, tối đa 499. Dùng [mẫu thân PR](pr-1-body.md).

## Nghiệm thu

1. Trong trình đọc dạng thẻ, lời văn của toàn bộ kịch bản hoặc cảnh đã chọn hiện trước phần đối chiếu và **Nhận toàn bộ nháp**. Phần đầu cảnh nhìn thấy ngay khi mở.
2. Giữ **Bản nháp AI**, **Bản đang viết** và thông tin giữ bản cũ ở cùng nơi với nút nhận. Nội dung đang viết và quyền quyết định nhận vẫn thuộc tác giả.
3. Mở bằng bàn phím đưa tiêu điểm tới nội dung. **Quay lại card** trả tiêu điểm về nút đã mở. Các thao tác đọc và chọn cảnh không ghi hoặc gọi AI.

## Trình tự và cách kiểm

1. Thêm `node tests/draft-reader-content-first.browser.cjs` vào lượt context dùng fixture SQLite tạm. RED trên dev ở 320×900, 390×900 và 1440×900 vì nhóm đối chiếu đứng trước văn bản kịch bản.
2. Đưa nhóm nhận nháp xuống sau nội dung trong trình đọc, dùng lại khả năng nhận và cơ chế điều hướng hiện có.
3. GREEN với cùng ca cho toàn văn và một cảnh. Kiểm lời văn vừa mở, thứ tự DOM và hiển thị, tiêu điểm quay lại, cùng số yêu cầu ghi.
4. Chạy suite context, bộ browser mobile và `pnpm typecheck && pnpm lint && pnpm test && pnpm build && git diff --check`. Đối chiếu diff trước khi mở PR vào `dev`.

## Kết quả kiểm thử

- RED tại `821c791`. Cả 320, 390 và 1440 px mở được trình đọc nhưng đều lỗi kiểm tra thứ tự vì khối đối chiếu và nút nhận đứng trước nội dung kịch bản.
- GREEN với cùng ca trên Chrome, bản production và SQLite tạm. Cả ba độ rộng thấy dòng đầu khi mở, đọc được toàn bộ hoặc một cảnh trước phần đối chiếu, và quay về đúng nút Đọc nháp bằng bàn phím. Đọc và đổi cảnh giữ nguyên bản đang viết cùng số lượt ghi. Ca mới chạy trong job browser qua suite context và chạy riêng được.
- Suite context và 46/46 ca mobile đều qua, gồm nhận nháp và giữ kịch bản cũ trong lịch sử. Typecheck, lint, 31 bộ test frontend, build production và kiểm tra khoảng trắng trong diff đều qua.

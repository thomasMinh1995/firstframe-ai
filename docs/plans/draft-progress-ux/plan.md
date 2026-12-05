# Task 8 · Làm rõ tiến độ tạo nháp

Loại `fix` · Issue #176

- Nhánh `fix/draft-progress-ux` từ `dev` tại `13637d503ef139b02b4939183a9be849625add32`.
- Một PR vào `dev`, dự kiến khoảng 230 dòng thêm và xóa, tối đa 499. Thân PR theo `pr-1-body.md`.

## Phạm vi và nghiệm thu

1. Hiện bước đang chạy và phần đã lưu ngay đầu lượt tạo, trong cả hai cách xem. Thời điểm chờ tác giả được phân biệt với trạng thái đang xử lý.
2. Đặt lối tới câu hỏi làm rõ cạnh trạng thái chờ. Mở câu hỏi đưa tiêu điểm đến lựa chọn, còn việc gửi tiếp vẫn do tác giả quyết định. Với lượt có thể phục hồi, đặt nút tiếp tục và lý do chặn cạnh trạng thái.
3. Khi nháp có thể nhận, hiện riêng Bản nháp AI và Bản đang viết cạnh nút nhận, cả ở phần tiến độ và khi đang đọc nháp. Hiện rõ bản đang viết cũ sẽ được giữ trong lịch sử. Dùng cơ chế nhận và lưu có sẵn.
4. Kiểm ở 320 px và 390 px. Ca browser dùng fixture QA với SQLite tạm, cho dừng provider giả ở bước đang chạy để kiểm trạng thái, rồi tiếp tục và nhận nháp. Xác nhận bản đang viết chỉ thay đổi sau thao tác nhận.

## Trình tự

1. Thêm ca mobile và chạy trên bản production từ `dev`. Ghi lỗi do thiếu trạng thái và thao tác cạnh nhau.
2. Sắp xếp lại trạng thái và hành động trong component lượt tạo. Giữ các kỳ vọng hiện có về theo dõi, lưu riêng và nhận nháp.
3. Chạy lại suite mobile và `pnpm typecheck && pnpm lint && pnpm test && pnpm build && git diff --check`. Đối chiếu diff rồi mở PR vào `dev`.

## Kết quả kiểm chứng

- RED tại `13637d5`: 30/32 ca mobile qua. Hai ca mới đỏ vì thiếu vùng trạng thái có thao tác tiếp tục ở 320 px và 390 px.
- GREEN trên bản production với Chrome, provider giả và SQLite tạm. 32/32 ca mobile qua, gồm 16/16 tại mỗi chiều rộng. Ca mới kiểm trạng thái chờ, bước tạo Story plan đang chạy, nội dung đã lưu, lựa chọn nhận và bản cũ trong lịch sử.
- Typecheck, lint, 31 suite frontend, production build và diff check đều qua. Hai suite backend cho lượt tạo và tiến độ qua 53 ca.

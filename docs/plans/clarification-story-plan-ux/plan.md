# Task 6 · Sắp xếp lại Làm rõ và Khung truyện

Loại `fix` · Issue #172

- Nhánh `fix/clarification-story-plan-ux` từ `dev` tại `d26ea95d2000f6707af3188f9e4cf5e5d28cb263`.
- Một PR vào `dev`, dự kiến khoảng 220 dòng thêm và xóa, tối đa 499. Thân PR theo `pr-1-body.md`.

## Phạm vi và nghiệm thu

1. Giữ phần FirstFrame đã hiểu trước các câu hỏi. Đánh dấu từng câu tác giả đã quyết hoặc còn mở cho AI đề xuất. Cập nhật trạng thái khi sửa câu trả lời tại chỗ. Đặt nút Tạo khung truyện cạnh trạng thái lựa chọn, kể cả khi còn câu bỏ trống.
2. Hiển thị tóm tắt, Mở đầu, Phần giữa và Kết thúc trước tiến trình tạo đã hoàn tất. Tiến trình hoàn tất có thể mở lại. Giữ khả năng xem tiến trình đang chạy và lỗi, đọc bản đã lưu sớm, sửa từng mốc và chọn nhận đề xuất.
3. Cho đọc trước nhận xét của FirstFrame ngay tại mốc chính khi góp ý còn hiện hành và trích dẫn khớp nguồn. Dùng luồng xem góp ý hiện có để đọc đầy đủ. Góp ý chung, mốc phụ và góp ý thuộc bản cũ giữ ngữ cảnh đã có.

## Trình tự

1. Thêm ca browser cho Làm rõ, tiến trình Khung truyện và kiểm tra góp ý tại mốc. Chạy trên baseline bằng SQLite tạm và fixture QA. Ghi nhận lỗi vì giao diện chưa phân biệt lựa chọn hoặc chưa gắn nhận xét tại mốc.
2. Đổi thứ tự và nhãn ở các thành phần hiện có. Giữ nguồn quyết định và đường dẫn quay lại đúng mốc. Giữ kỳ vọng của các ca cũ.
3. Chạy lại ở 320 px và 390 px. Chạy `pnpm typecheck && pnpm lint && pnpm test && pnpm build && git diff --check` trong frontend. Đối chiếu diff và mở PR vào `dev`.

## Kết quả kiểm chứng

- RED tại `d26ea95`: suite mobile qua 24/26. Hai ca mới lỗi vì câu đã trả lời chưa được đánh dấu. Ca góp ý với fixture của Story plan lỗi vì thiếu nhận xét tại mốc chính.
- GREEN trên bản production với Chrome và SQLite tạm: 26/26 ca mobile, 13/13 ở mỗi chiều rộng. Ca mới kiểm cả trạng thái lựa chọn, thứ tự đọc và khả năng mở lại tiến trình.
- Suite góp ý tại mốc qua ở 320 px, 390 px và 1440 px, kể cả khi nội dung đã sửa khiến góp ý cũ. Hướng dẫn bảy bước cũng qua. Typecheck, lint, 31 suite frontend, production build và diff check đều qua.

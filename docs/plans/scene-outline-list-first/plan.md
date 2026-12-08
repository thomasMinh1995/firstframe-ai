# Task 7 · Ưu tiên danh sách cảnh trong Dàn cảnh

Loại `fix` · Issue #174

- Nhánh `fix/scene-outline-list-first` từ `dev` tại `2f41ed0d96ebbcf1d5deb3459b7afce531212cf3`.
- Một PR vào `dev`, dự kiến khoảng 240 dòng thêm và xóa, tối đa 499. Thân PR theo `pr-1-body.md`.

## Phạm vi và nghiệm thu

1. Đưa danh sách cảnh lên trước biểu mẫu gợi ý. Ưu tiên tên, mục tiêu và điều cần giữ hoặc tránh trên thẻ. Khi cảnh chưa có mục tiêu, dùng đóng góp của cảnh hoặc diễn tiến để người viết vẫn nhận ra nội dung.
2. Thu gọn biểu mẫu gợi ý, cho mở lại khi cần và giữ nội dung đang nhập. Dùng tùy chọn hiện hình phác đã giữ trên danh sách. Mở cảnh vẫn vào đúng nơi chỉnh sửa. Với dàn cảnh rỗng, giữ cả đường tự thêm cảnh lẫn gợi ý danh sách.
3. Rút gọn các nhãn của Story plan nguồn. Hiển thị tên phim đầy đủ, số bản lịch sử và thời điểm bên dưới. Với bản đang lưu, ghi rõ thời điểm cập nhật dự án. Khi bắt đầu dàn cảnh, giữ đúng ID nguồn đã chọn.

## Trình tự

1. Dùng fixture QA và SQLite tạm trên bản production từ baseline. Chạy hai ca mới ở 320 px và 390 px để xác nhận sai thứ tự danh sách và nhãn nguồn bị cắt.
2. Sắp xếp lại component hiện có và thêm phần thông tin nguồn. Cập nhật thao tác mở mục gợi ý và hình phác trong các ca cũ. Giữ các kỳ vọng về dữ liệu và chức năng.
3. Chạy lại browser suite ở 320 px và 390 px. Chạy `pnpm typecheck && pnpm lint && pnpm test && pnpm build && git diff --check` trong frontend. Đối chiếu diff và mở PR vào `dev`.

## Kết quả kiểm chứng

- RED tại `2f41ed0`: 26/30 ca mobile qua. Ở cả hai chiều rộng, danh sách đứng sau biểu mẫu gợi ý và ít nhất một nhãn nguồn vượt chiều rộng ô chọn.
- GREEN trên bản production với Chrome và SQLite tạm: 30/30 ca mobile, 15/15 tại mỗi chiều rộng. Ca mới kiểm thứ tự danh sách, khả năng mở gợi ý và hình phác, tên phim và ngày giờ của nguồn. Tạo đề xuất cho dàn cảnh rỗng vẫn giữ danh sách rỗng cho tới khi người viết chọn dùng.
- Suite mobile chờ bước Viết khả dụng sau reload rồi mở menu, với các kỳ vọng có sẵn. Typecheck, lint, 31 suite frontend, production build và diff check đều qua.
- Suite bổ sung `author-led-workflow.browser.cjs` dừng ở cùng phép kiểm tra thông báo đổi nguồn trên cả `dev` và bản sửa. Hai ca mobile đối chiếu nguồn và quay về cảnh đang viết vẫn qua ở cả hai chiều rộng.

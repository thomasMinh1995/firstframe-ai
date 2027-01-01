# P0 · 06 · Viết cảnh đầu từ Chất liệu

Refs #989 · feat/first-scene-entry → dev · 44709ad0cec777279bbd6ae4d751cfb1b79208ed · dự toán 410 dòng.

- Kiểm riêng trên dev theo yêu cầu. PR 03 và 05 chưa tích hợp. Tái sử dụng hàng đợi lưu và API nguồn hiện có. Không thêm chế độ, migration, cờ, thao tác AI hoặc thay đổi điều kiện bàn giao. PR 07 mới nối trang viết và tùy chọn chép hành động.
- Dự án mới có ý tưởng. Mở và đóng bằng bàn phím không tạo khung. Gõ diễn tiến hoặc tên phim để tự lưu. Giữ tên dự án, Beginning, Middle và Ending riêng. Đợi lưu, duyệt tên xuất PDF, tạo dàn cảnh một lần, lưu cảnh có UUID trước khi đặt tiêu đề. Không lấy tiêu đề cảnh làm tên phim.
- Khi mở lại, hiển thị theo dữ liệu đã lưu và lựa chọn của tác giả. Giữ nguyên khung đã có, mở lại dàn cảnh hoặc kịch bản hiện hành. Lỗi phải giữ chữ, chặn ghi đè và cho kiểm tra lại. Đang lưu dùng trạng thái chung, xong đưa tiêu điểm tới tiêu đề cảnh.
- Kiểm đỏ trên Chrome khi thiếu nút Viết cảnh đầu. Chạy lại trên 1440, 320 và 390 px, thử Tab, Enter, focus, IME, đóng mở, giới hạn chữ, nhấn hai lần và mất phản hồi. Kiểm X03 bằng pypdf trên SQLite tạm. Chạy chuỗi kiểm frontend và bộ thử di động.
- Nếu sai nguồn, mất chữ hoặc tạo trùng, dừng tạo mới. Kiểm ID, revision, tên và PDF đã giữ trên bản sao bằng mã trước thay đổi. Dữ liệu vẫn dùng định dạng hiện có.

Refs #994

## Từ dàn cảnh đến trang viết

- Khi có một cảnh đủ tên và diễn tiến, tác giả có thể mở trang viết trống hoặc chủ động dùng diễn tiến làm một khối hành động. Chỉ lấy nội dung từ cảnh nguồn đã lưu. Giữ nguyên tên phim, lịch sử và lựa chọn PDF.
- Tạo kịch bản và khối mở đầu trong cùng lần ghi. Nếu mất phản hồi, đọc lại đúng dự án, mã yêu cầu, nguồn và khối. Không tự gửi lại. Không thay bản đang viết hoặc tự phân tích lời thoại.
- Nhánh `feat/first-scene-resume` từ `dev` ở `9741b083b83d15d754a0d14c62f2067b38a541bd`. Kiểm độc lập từ Dàn cảnh. PR 06 đảm nhiệm nhập cảnh từ Chất liệu. PR 07a và 07b mới nối thêm cảnh. Giữ issue mở cho nghiệm thu tích hợp.

## Kiểm tra

- Trên mã nền, test gửi lựa chọn mới phải thất bại vì API chưa hỗ trợ. Sau sửa, kiểm một khối hoặc không khối, nguồn, trùng yêu cầu, xung đột, lưu lại và PDF bằng SQLite tạm và provider giả.
- Chạy `pnpm typecheck && pnpm lint && pnpm test && pnpm build && git diff --check`. Dùng `ui_workspace_fixture.py` cho `pnpm test:browser:screenplay-mobile`, kiểm thêm desktop và bàn phím.
- Nếu mở sai nguồn hoặc tạo trùng, dừng tạo mới. Đọc lại bản lưu, lịch sử và PDF trên bản sao bằng mã trước thay đổi. Dữ liệu vẫn dùng định dạng kịch bản cũ.

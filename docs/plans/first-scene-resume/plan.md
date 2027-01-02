# P0 · 07 · Mở trang viết từ cảnh đầu

Refs #994

## Từ dàn cảnh đến trang viết

- Khi có một cảnh đủ tên và diễn tiến, tác giả có thể mở trang viết trống hoặc chủ động dùng diễn tiến làm một khối hành động. Chỉ lấy nội dung từ cảnh nguồn đã lưu. Giữ nguyên tên phim, lịch sử và lựa chọn PDF.
- Tạo kịch bản và khối mở đầu trong cùng lần ghi. Nếu mất phản hồi, đọc lại đúng dự án, mã yêu cầu, nguồn và khối. Không tự gửi lại. Không thay bản đang viết hoặc tự phân tích lời thoại.
- Nhánh `feat/first-scene-resume` từ `dev` ở `9741b083b83d15d754a0d14c62f2067b38a541bd`. Kiểm độc lập từ Dàn cảnh. PR 06 đảm nhiệm nhập cảnh từ Chất liệu. PR 07a và 07b mới nối thêm cảnh. Giữ issue mở cho nghiệm thu tích hợp.

## Kiểm tra

- Trên mã nền, test gửi lựa chọn mới phải thất bại vì API chưa hỗ trợ. Sau sửa, kiểm một khối hoặc không khối, nguồn, trùng yêu cầu, xung đột, lưu lại và PDF bằng SQLite tạm và provider giả.
- Chạy `pnpm typecheck && pnpm lint && pnpm test && pnpm build && git diff --check`. Dùng `ui_workspace_fixture.py` cho `pnpm test:browser:screenplay-mobile`, kiểm thêm desktop và bàn phím.
- Nếu mở sai nguồn hoặc tạo trùng, dừng tạo mới. Đọc lại bản lưu, lịch sử và PDF trên bản sao bằng mã trước thay đổi. Dữ liệu vẫn dùng định dạng kịch bản cũ.

- M02, M03, M04, M05. Dùng lại hàng đợi lưu, thao tác mở cảnh và trang viết hiện có. Hiển thị lựa chọn trong Dàn cảnh, mặc định tắt. Chỉ hiện khi chưa có kịch bản hiện hành. Dẫn về ô thiếu, khóa trong lúc ghi, đưa tiêu điểm vào trình viết khi thành công. Khi chưa rõ kết quả, kiểm tra lại hoặc mở bản đã lưu. Thử 1440, 320, 390 px và đổi dự án.
- Dự toán 410 dòng. Không đưa mã PR 01–06 vào nhánh. Đối chiếu lại xác nhận cảnh báo của PR 04 và luồng PR 05, 06 khi tích hợp.

## Kết quả và lưu ý tích hợp

- Trước khi sửa, API trả 422 với lựa chọn cảnh đầu và Chrome chưa tìm thấy ô chọn. Sau sửa, 105 ca backend và 65 bộ kiểm thử frontend đạt. Thử cả hai lựa chọn ở 1440, 320 và 390 px, bao gồm mất phản hồi, lưu, mở lại và kiểm nội dung PDF.
- Khi ghép thử với PR 04 (#966), hai tệp screenplays.py trong routes và schemas cùng sửa phần khai báo và import. Trên bản sao tạm, giữ cả ScriptBlock, StartManualScreenplay và lựa chọn cảnh đầu rồi chạy đạt 36 ca. Cần xử lý lại khi tích hợp. Nhánh này vẫn độc lập với PR 04.

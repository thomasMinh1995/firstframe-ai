# P0 · 07b · Viết tiếp cảnh cuối

Refs #1002

## Viết tiếp từ Dàn cảnh

- P0 07b, nhánh `feat/continue-screenplay` từ `dev` ở `95ff2385ebaa47b3bf9e236c67e652e84dc8330f`. UI độc lập theo mục 3C, M09 và M10. Dự toán 375 dòng. Hợp đồng nối cảnh thuộc PR 07a (#1001). Không đưa mã máy chủ vào nhánh.
- Từ Viết & sửa, đợi lưu rồi mở Dàn cảnh. Chỉ đề nghị nối khi các cảnh cũ còn nguyên và đã lưu cảnh mới. Nêu số giữ lại, số thêm, thời lượng đã phân bổ nếu có. Tách lựa chọn bản trắng, đi qua xác nhận lưu lịch sử. Đưa tiêu điểm tới cảnh đầu tiên vừa nối.
- Gửi đúng mã yêu cầu, phiên bản kịch bản và dàn cảnh. Khi mất phản hồi hoặc gặp xung đột, đối chiếu bản đang viết và lịch sử. Không tự gửi lại, tạo bản trắng hoặc khôi phục bản cũ. Máy chủ chưa hỗ trợ thì giữ bản đã viết.
- Dùng lại nút, khung và màu Workspace. Kiểm với nội dung Lá thư ngày mưa của bộ QA, bàn phím, focus và Chrome 1440, 320, 390 px. Xác minh hai PDF ở bản ghép thử với PR 07a. Giữ issue cho nghiệm thu tích hợp.

## Kiểm thử và khôi phục

Trên mã nền, kiểm `scene-contract.cjs` với một cảnh đã viết và một cảnh mới, kỳ vọng thiếu lựa chọn viết tiếp. Sau sửa chạy lại cùng ca và `pnpm typecheck && pnpm lint && pnpm test && pnpm build && git diff --check`. Dùng fixture QA với SQLite tạm, không dùng AI thật, chạy `pnpm test:browser:screenplay-mobile`.

Dừng thao tác nối nếu thấy sai nguồn, mất chữ hoặc tạo trùng. Đọc lại kịch bản, lịch sử và PDF đã chọn bằng mã trước thay đổi trên bản sao. Khi quay lui frontend, dữ liệu vẫn dùng định dạng cũ.

## Bằng chứng và lưu ý khi tích hợp

- Mã nền `95ff2385` thiếu lựa chọn viết tiếp trong `scene-contract.cjs`. Sau sửa, cùng ca đạt. Kiểm API giả lập gồm 409, 422, mất kết nối, sai nguồn, bản đã vào lịch sử, mất khối hoặc lựa chọn PDF thay đổi. Typecheck, lint, 65 bộ test, build và kiểm diff đều đạt.
- Chrome 159, 1440, 320 và 390 px. Dùng Tab, Shift+Tab, Enter, Escape và Space. Trên dev, lệnh nối bị từ chối và không đổi kịch bản. Chỉ sau khi tích ô xác nhận mới tạo bản trắng và lưu nguyên bản cũ vào lịch sử. Đã chuyển thao tác đặt tiêu điểm sang sau khi mở khóa giao diện lưu.
- Nút viết tiếp có tỷ lệ tương phản chữ 9,84 trên nền nút. Viền focus 3 px có tỷ lệ 5,66 trên nền khung. Chữ trong khung có tỷ lệ 13,20. Dùng màu Workspace hiện có.
- Mô phỏng ghép từng PR cho thấy cần giữ cả xử lý trường thiếu và xác nhận cảnh báo của PR 05 trong SceneOutlineEditor.tsx và ScreenplayEditor.tsx. Đối chiếu thêm tham số mở cảnh đầu của PR 07 ở SceneOutlineEditor.tsx. Sau tích hợp, dùng cùng xác nhận của PR 04 và 05 cho lệnh nối. Hiện máy chủ dev chưa có hợp đồng PR 07a.

## Kiểm với API và PDF

Chrome 159 và bộ QA dùng cổng cục bộ 3037, 8037 do cổng mặc định đang có phiên khác. Lượt `pnpm test:browser:screenplay-mobile` đạt 63/64. Ca `chon-luot-tao-nhap` gặp timeout 10 giây khi mở dự án ở 390 px, chạy lại riêng với cùng ngưỡng đã đạt. Ca nối cảnh mới đạt ở cả hai kích thước.

Kiểm riêng với máy chủ dev và bản ghép tạm có PR 07a ở `395d08b3`, dùng SQLite cách ly, không gọi AI thật. Trong bộ di động mặc định, trình duyệt mô phỏng máy chủ từ chối chế độ nối. Với fixture đã hỗ trợ, thêm `FIRSTFRAME_QA_APPEND=1` khi chạy bộ di động để kiểm nhánh nối thật. Biến này chỉ dùng trong kiểm thử.

- 6/6 lượt bàn phím trên hai phiên bản máy chủ, 1440, 320 và 390 px. Thử riêng có thời gian chờ 60 giây trên máy tải cao. Ở 320 px, mất phản hồi ghi và mất lần đọc lại đầu, kiểm tra lại chỉ phát sinh GET. Đã xác nhận đúng một POST nối và tiêu điểm ở tiêu đề cảnh thứ hai.
- Đọc sáu PDF bằng pypdf. Bản A chỉ có cảnh gốc. Bản B giữ thoại, người nói, tiêu đề đã sửa và có thêm hành động mới. Không thay lựa chọn PDF A. Chưa nghiệm thu staging hoặc cả chuỗi P0.

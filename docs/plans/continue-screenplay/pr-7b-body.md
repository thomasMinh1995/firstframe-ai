Refs #1002

## Viết tiếp từ Dàn cảnh

- P0 07b, nhánh `feat/continue-screenplay` từ `dev` ở `95ff2385ebaa47b3bf9e236c67e652e84dc8330f`. UI độc lập theo mục 3C, M09 và M10. Dự toán 375 dòng. Hợp đồng nối cảnh thuộc PR 07a (#1001). Không đưa mã máy chủ vào nhánh.
- Từ Viết & sửa, đợi lưu rồi mở Dàn cảnh. Chỉ đề nghị nối khi các cảnh cũ còn nguyên và đã lưu cảnh mới. Nêu số giữ lại, số thêm, thời lượng đã phân bổ nếu có. Tách lựa chọn bản trắng, đi qua xác nhận lưu lịch sử. Đưa tiêu điểm tới cảnh đầu tiên vừa nối.
- Gửi đúng mã yêu cầu, phiên bản kịch bản và dàn cảnh. Khi mất phản hồi hoặc gặp xung đột, đối chiếu bản đang viết và lịch sử. Không tự gửi lại, tạo bản trắng hoặc khôi phục bản cũ. Máy chủ chưa hỗ trợ thì giữ bản đã viết.
- Dùng lại nút, khung và màu Workspace. Kiểm với nội dung Lá thư ngày mưa của bộ QA, bàn phím, focus và Chrome 1440, 320, 390 px. Xác minh hai PDF ở bản ghép thử với PR 07a. Giữ issue cho nghiệm thu tích hợp.

## Kiểm thử và khôi phục

Trên mã nền, kiểm `scene-contract.cjs` với một cảnh đã viết và một cảnh mới, kỳ vọng thiếu lựa chọn viết tiếp. Sau sửa chạy lại cùng ca và `pnpm typecheck && pnpm lint && pnpm test && pnpm build && git diff --check`. Dùng fixture QA với SQLite tạm, không dùng AI thật, chạy `pnpm test:browser:screenplay-mobile`.

Dừng thao tác nối nếu thấy sai nguồn, mất chữ hoặc tạo trùng. Đọc lại kịch bản, lịch sử và PDF đã chọn bằng mã trước thay đổi trên bản sao. Khi quay lui frontend, dữ liệu vẫn dùng định dạng cũ.

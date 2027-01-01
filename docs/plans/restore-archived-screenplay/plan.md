# P0 · PR 05a · Khôi phục bản đã lưu sau khi thay dàn cảnh

Refs #974 · fix/restore-archived-screenplay → dev · 146e3293031dd78c05991705880580402e525421 · dự toán 350 dòng.

- PR riêng theo yêu cầu, dùng hợp đồng sẵn có của dev. Không đưa thay đổi của PR 05 vào nhánh. Chỉ sửa luồng khi có lịch sử, giữ quyền theo dự án và không tạo thêm bản trắng.
- X04. Khi chưa có kịch bản hiện hành, mở Đọc & xuất từ menu, xem hướng dẫn, đọc và chọn bản lịch sử từ Workspace hoặc Bản đã lưu. Thiếu nội dung thì vẫn cho khôi phục để viết. Kiểm ID và revision trước khi ghi. Khi mất phản hồi chỉ đọc lại, không gửi lại. So ID, phiên bản và nội dung trước khi xác nhận.
- A10. Khôi phục nguyên nguồn, bảo toàn khung, dàn cảnh và PDF đã chọn. Writer bị chặn nếu thời lượng khác. Góp ý do tác giả yêu cầu phải dùng nguồn đã giữ. Không gọi model thật.
- Đỏ trên mã nền với test_restore_without_current_after_replan (404) và archived-screenplay.cjs (menu khóa). Chạy lại, kiểm suite thời lượng, quyền, kịch bản, góp ý, chọn nguồn và PDF. Chạy typecheck, lint, test, build, git diff --check, Chrome 320, 390, 1440 px. Dùng mẫu Lá thư, SQLite tạm, CSS và nhãn VI/EN sẵn có.
- Dừng nếu sai nguồn, mất chữ hoặc thay lựa chọn cũ. Trở về giao diện và API trước PR trên bản sao. Đối chiếu lịch sử, nội dung, tải lại PDF trước khi cho sửa tiếp. Không cần di chuyển dữ liệu.

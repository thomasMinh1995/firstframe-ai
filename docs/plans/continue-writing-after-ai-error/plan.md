# P0 · Trở lại bản viết sau lỗi AI

PR 11 · Refs #1018 · `fix/continue-writing-after-ai-error` → `dev` tại `e76494869c8591ab517d1be720eb619b28720d91`. Dự toán 320 dòng. Không merge.

1. Viết test cho trợ lý cảnh. Trên dev chạy `node tests/continue-writing.cjs <compiled>` sau biên dịch Workspace. Khi lỗi hoặc hủy, dự kiến thiếu nút tiếp tục.
2. A07 dùng lại nút và màu hiện có. Khi đang chạy giữ thao tác dừng. Khi đã dừng hoặc lỗi, cho biết phần được giữ và đưa về ý tưởng, câu trả lời, khung, dàn cảnh hay cảnh đang sửa. Nếu mất tín hiệu, giữ kiểm tra trạng thái. Đóng bảng không hủy phía máy chủ.
3. A08 giữ nháp riêng, chỉ nhận qua xác nhận hiện có. Ngăn thử lại theo lịch sau khi chọn viết tay. Giữ khóa khi đang ghi. Không mở lượt cạnh tranh.
4. M06 kiểm tra phản hồi muộn, đổi dự án và hai cửa sổ. Không nhận kết quả sai nguồn, thay chữ đang sửa hay tự đổi revision để gửi lại.
5. Kiểm VI/EN, bàn phím, màn hình hẹp, desktop với dữ liệu mẫu của ui_workspace_fixture và kịch bản Lá thư ngày mưa. Chạy typecheck, lint, test, build, hồi quy browser và backend liên quan. Không gọi model thật.

Chưa ghép PR 07b, 08, 10. Chỉ điều hướng tới các vùng có thật trên dev. Kiểm lại hai lối tạo bản đầu sau tích hợp. Hoàn tác bằng cách revert thay đổi frontend, không có migration.

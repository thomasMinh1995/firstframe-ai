## Báo đúng trạng thái khi dàn cảnh bị chặn trước Writer

Closes #463 · `fix/report-blocked-draft-outline-accurately` → dev · 380 dòng dự kiến.

Sau #177, lượt #460 hiển thị đã lưu dàn cảnh dù chỉ có khung trống. Tách tiến độ kỹ thuật khỏi nội dung đã được chấp nhận. Đồng bộ tổng quan và thẻ. Nêu đúng bước và nguyên nhân an toàn, giữ phần đã lưu, không báo số cảnh giả. Phân biệt lỗi dịch vụ và lỗi điểm dừng. Kiểm dữ liệu trống, đang chạy, bị chặn, đã có cảnh, tiếp tục. Thử bàn phím, chiều rộng 320 và 390 px.

Dự kiến kiểm `pnpm test && pnpm run test:browser:screenplay-mobile` cùng các yêu cầu trong [kế hoạch](plan.md). Ghi SHA nền, kết quả và kích thước diff khi triển khai.

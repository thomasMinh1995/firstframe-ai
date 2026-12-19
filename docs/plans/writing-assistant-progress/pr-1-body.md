Closes #615

## Trợ lý trong Viết & sửa
- Góp ý và Sửa hiển thị bước xử lý theo sự kiện của máy chủ, gắn với yêu cầu và cảnh. Thanh thu gọn giữ chỗ đọc trên desktop và mobile.
- Mất phản hồi cho phép kiểm tra lượt cũ. Thử lại sau lỗi đã xác nhận cần thao tác của tác giả. Giữ nguyên bước xem trước và xác nhận thay đổi.

## Kiểm chứng
- Đỏ trên dev `1240d98` với `tro-ly-feedback` và `tro-ly-writing` do báo chưa rõ kết quả ngay khi gửi. Đã bắt thêm lỗi cuộn về nút mở khi thu gọn.
- Xanh với `pnpm typecheck && pnpm lint && pnpm test && pnpm build && git diff --check` và `pnpm test:browser:screenplay-mobile`. Đã qua 46 bộ kiểm thử frontend và 56 ca mobile.
- Chrome với SQLite tạm và AI giả lập, 1440, 390 và 320 px. Đã thử Tab, Shift+Tab, Enter, Esc, tiêu điểm, giảm chuyển động, đổi cảnh, mất kết nối, thử lại, đối chiếu nguồn và xác nhận phương án.
- Tổng thay đổi so với dev là 489 (411 thêm, 78 xóa) dòng.

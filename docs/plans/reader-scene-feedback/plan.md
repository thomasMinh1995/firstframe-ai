# P0 · Góp ý từ Đọc & xuất

PR 10 · Refs #1013 · `feat/reader-scene-feedback` → `dev` tại `3c1f4759dc5c1dacadb6872f10cbc404149aa2e5`. Dự toán 310 dòng. Không merge.

1. A06 thêm kiểm thử cho bản đang viết, lịch sử, bản PDF và cảnh trống. Chạy `node tests/screenplay-selection-contract.cjs <compiled>` sau khi biên dịch Workspace. Dự kiến thiếu hành động mở góp ý.
2. Mở bảng góp ý trong Viết & sửa theo ID cảnh. Đóng bảng quay về vị trí đọc. Giữ lựa chọn PDF độc lập. Bản cũ cho xem nguồn và mở thư viện để tự quyết định khôi phục.
3. A09 và A10 kiểm nội dung đã lưu, phiên bản và nguồn trước khi gửi. Nếu dàn cảnh khác, hiển thị nguồn đi cùng kịch bản và chờ đối chiếu riêng. Không gọi model khi chuyển bước.
4. Chạy lại kiểm thử, lint, typecheck, build và thử trình duyệt với dữ liệu giả. Kiểm lấy lại focus ở màn hình hẹp, số yêu cầu và đích gửi. Kiểm tích hợp sau với PR 05a và 09.

Rủi ro chính là gửi nhầm cảnh khi đổi bản hoặc mất lựa chọn PDF. Giữ trạng thái trong trình đọc, chặn yêu cầu đã cũ. Có thể hoàn tác commit giao diện và kiểm thử, không đổi dữ liệu hay API.

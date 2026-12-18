# Trợ lý Viết & sửa · #615

Bản sửa `fix/writing-assistant-progress` từ `dev` tại `1240d980dc`. Một PR vào `dev`, dự toán 460 dòng thêm và xóa gồm kiểm thử và tài liệu. Hai P0 dùng chung vòng đời yêu cầu và vùng hiển thị.

## Nghiệm thu
1. Giữ hai thao tác Góp ý và Sửa cùng kiểm tra phạm vi hiện có. Từ lúc gửi đến khi có kết quả, phản ánh bước thật, cho mở chi tiết và thu gọn. Không báo chưa rõ kết quả trong lúc chờ.
2. Giữ vị trí trang viết. Tiến độ chỉ nằm ở trợ lý bên phải hoặc bảng dưới trên mobile. Khi đổi cảnh vẫn cho về đúng cảnh đã gửi. Khi xong, xem đúng góp ý hoặc phương án. Chỉ áp dụng sau khi tác giả xác nhận.
3. Lượt mất phản hồi cần kiểm tra theo mã yêu cầu. Không gọi lại tự động. Lỗi đã xác nhận cho thử lại có chủ đích, giữ bản tác giả và kiểm tra nguồn.
4. Dùng nội dung từ Viết & sửa và fixture Lá thư ngày mưa, theo demo Vải đầu mùa, màu Indigo & Peach hiện có, nhãn Việt và Anh.

## Thứ tự kiểm
- Thêm ca giữ phản hồi vào `frontend/tests/screenplay-mobile.browser.cjs`, chạy trên dev với SQLite tạm và AI giả lập. Kỳ vọng đỏ khi hiện cảnh báo sai hoặc tiến trình ngoài trợ lý.
- Nối trạng thái và bố cục rồi chạy lại. Thử Chrome desktop, 320 và 390 px, bàn phím, giảm chuyển động, đổi cảnh, lỗi, kiểm tra lại, xem trước và đổi nguồn.
- Chạy `pnpm typecheck && pnpm lint && pnpm test && pnpm build && git diff --check`, suite mobile, kiểm tương phản, tự rà diff và CI.

## Kết quả kiểm tra
- Cơ sở kiểm tra ban đầu là `1240d980dc`. Đã cập nhật nhánh lên `93d7fc7059` sau #616, giữ nguyên mã frontend làm mốc.
- Đỏ với hai ca `tro-ly-feedback` và `tro-ly-writing` của `pnpm test:browser:screenplay-mobile`. Giữ phản hồi trên dev làm lộ cảnh báo “Chưa rõ kết quả” ở 320 và 1440 px. Một ca bổ sung bắt được lỗi trả tiêu điểm làm nhảy trang khi cuộn sâu ở 320 và 390 px.
- Xanh trên Chrome, SQLite riêng và AI giả lập. Đã thử mẫu Vải đầu mùa từ `sampleProject.ts` ở 1440, 390 và 320 px. Phát chậm sự kiện của fixture để kiểm từng bước. Tab và Shift+Tab đi giữa nút thu gọn và chi tiết. Enter và Esc đóng mở đúng, trả tiêu điểm về thanh trạng thái và giữ vị trí đọc khi bật giảm chuyển động.
- Kiểm cả hai công cụ khi đổi cảnh trong lúc chờ. Đối chiếu sau mất phản hồi chỉ đọc dự án, thử lại sau lỗi dùng mã mới. Xem trước, quay lại và đổi nguồn giữ đúng kịch bản.
- Trên nền giấy, độ tương phản chữ chính là 15,08∶1, chữ lỗi 6,75∶1, nút phụ 8,48∶1, nút chính 9,84∶1 và viền tiêu điểm 6,47∶1.

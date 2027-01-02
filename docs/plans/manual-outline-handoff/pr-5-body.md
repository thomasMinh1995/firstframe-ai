Refs #968

## P0 · PR 05 · Từ dàn cảnh sang tự viết

- Mở đúng ô thiếu từ Dàn cảnh hoặc Viết & sửa. Đối chiếu với khung và ý tưởng, yêu cầu xử lý chênh lệch thời lượng. Giữ bước đồng ý lưu bản cũ vào lịch sử.
- Chỉ hiện lựa chọn tiếp tục khi nhận HTTP 422 có mã `manual_writing_warning` hợp lệ cho nguồn hiện tại. Đặt tiêu điểm vào Quay lại kiểm tra. Chỉ gửi xác nhận sau khi tác giả chọn, dùng lại mã yêu cầu. Xung đột không tự gửi lại. Nếu mất phản hồi, yêu cầu kiểm tra bản lưu.
- Nhắc số cảnh của đúng bản đã đọc khi bản đó từng vượt cảnh báo. Chỉ ra đoạn thiếu người nói. Không sửa API, cách lưu lịch sử hay nội dung PDF.

## Phạm vi kiểm thử

Nhánh `feat/manual-outline-handoff` độc lập vào `dev` tại `31b5cb0ec16e1ffe01a7a1ecbe96b4a2a41ced75`. Trên dev, lỗi 422 cũ vẫn chặn. Mẫu tự viết từ đầu cần #958, cảnh báo và dấu xác nhận khi đọc lại cần #966. Thử ghép riêng, không đưa commit của hai PR đó vào đây. Để issue mở đến khi nghiệm thu chung.

- Đỏ trên `599ff3cb` trước cập nhật tài liệu #967. Test manual-handoff nhận undefined. Hai ca Chrome 320 px thiếu nút sửa trường và báo chưa rõ kết quả sau 422.
- Chạy `pnpm typecheck && pnpm lint && pnpm test && pnpm build && git diff --check` từ frontend. Dùng fixture SQLite tạm cho `pnpm test:browser:screenplay-mobile` ở 320 và 390 px. Phản hồi cảnh báo trong suite độc lập là mô phỏng.
- Thử ghép #958 tại `9fdb2151` và #966 tại `be9b5847` trong thư mục riêng với AI và Import tắt. Dùng UI tạo dự án, tự viết khung, mở lại, dàn cảnh và tải PDF. Đối chiếu cả tệp tải và các lệnh POST. Thử xác nhận cùng lúc ở hai tab.
- Khi có dấu hiệu sai nguồn hoặc mất chữ, ngừng chuyển bước, quay về frontend cũ và đối chiếu bản hiện tại, lịch sử, các PDF đã giữ.

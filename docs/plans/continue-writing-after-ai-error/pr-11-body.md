Refs #1018

## P0 · PR 11

- Giúp tác giả tiếp tục tự viết sau lỗi, hủy hoặc mất kết nối với AI. Cho biết phần được giữ, đưa về đúng bước, phân biệt trạng thái chưa rõ và hủy đã xác nhận.
- Không tự nhận bản nháp riêng, không gửi lại khi chọn viết tay. Giữ cơ chế đối chiếu khi có sửa từ cửa sổ khác.
- Nhánh `fix/continue-writing-after-ai-error` từ `dev` tại `e76494869c8591ab517d1be720eb619b28720d91`. Dự toán 320 dòng gồm kiểm thử và tài liệu. PR độc lập, giữ issue mở cho kiểm tích hợp với 07b, 08 và 10. Không merge.

## Kiểm thử

Chạy `node tests/continue-writing.cjs <compiled>` trên frontend. Dự kiến thiếu lối tiếp tục trong bảng trợ lý trước sửa. Sau sửa kiểm trạng thái, đích quay lại, thao tác bằng bàn phím và số yêu cầu với API giả lập.

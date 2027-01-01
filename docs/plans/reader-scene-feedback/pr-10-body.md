Refs #1013

## P0 · PR 10

- Từ Đọc & xuất mở góp ý đúng cảnh. Chờ xác nhận gửi, đối chiếu riêng khi nguồn thay đổi. Quay về bản đọc và giữ PDF đã chọn.
- Bản lịch sử chỉ dẫn tới đúng bản trong thư viện. Giữ thao tác khôi phục riêng. Cảnh trống tiếp tục sửa tay.
- Nhánh `feat/reader-scene-feedback` vào `dev` từ `3c1f4759dc5c1dacadb6872f10cbc404149aa2e5`. Dự toán 310 dòng gồm test và tài liệu.
- Kiểm tích hợp với PR 05a và 09 sau. Nhánh độc lập, giữ issue mở. Không merge.

## Kiểm thử

Chạy `node tests/screenplay-selection-contract.cjs <compiled>` trong frontend. Trước sửa thiếu nút góp ý ở bản hiện tại. Sau sửa chỉ hiện ở cảnh đủ điều kiện. Chạy thêm trình duyệt với API giả lập, kiểm đích gửi, nguồn cũ và PDF.

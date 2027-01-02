Refs #1009

## P0 · PR 09

- Phân biệt chi tiết trong cảnh với thay đổi cấu trúc, lệnh phủ định và yêu cầu có nhiều đích. Kiểm lại cảnh khi tạo phương án.
- Nhánh `fix/vietnamese-revision-target` vào `dev` từ `67ae4417cbb9c5d1ca09bd0d4e4d29f5c71522e4`. Dự toán 260 dòng gồm test và tài liệu.
- Độc lập với PR 01 đang mở. Giữ nguyên luồng xác nhận, bảo vệ lời thoại, bằng chứng, bản xem trước và hoàn tác. Giữ issue mở để kiểm tích hợp. Không merge.

## Kiểm thử

Chạy `python -m pytest -q tests/test_screenplay_revisions.py -k revision_target` trên backend cách ly. Trước sửa dự kiến sai phạm vi cho cánh hoa, phủ định và lệnh mơ hồ. Sau sửa chỉ gửi đúng cảnh đã xác nhận cho Writer. Chạy thêm hồi quy Writer, stream và frontend.

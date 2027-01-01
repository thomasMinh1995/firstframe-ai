# P0 · Xác nhận đúng cảnh trước khi sửa

Refs #1009

PR 09 · `fix/vietnamese-revision-target` → `dev` từ `67ae4417cbb9c5d1ca09bd0d4e4d29f5c71522e4`. Dự toán 260 dòng. Xem [thân PR](pr-9-body.md) cho lệnh kiểm thử đỏ và xanh.

1. A05. Khóa hành vi bằng các cặp có dấu, không dấu và phủ định, giữ tương thích tiếng Anh. Phân biệt chi tiết trong cảnh, đổi cấu trúc, nhiều cảnh và đích mơ hồ.
2. Ưu tiên cảnh đã chọn. Khi tác giả nêu đích khác rõ ràng, cho xem trước đích đó, yêu cầu xác nhận đúng ID mới được gửi. Không tự đổi ID lúc gọi Writer.
3. A04. Dùng API thật với SQLite tạm và Writer giả. Kiểm số lần gọi, nguồn lưu, khối thoại và người nói. Ca bị chặn phải giữ nguyên bản đang viết, không tạo đề xuất. Giữ nguyên validate_note và validate_preview.
4. Kiểm hồi quy frontend, backend và CI. PR 01 bổ sung kiểm thử hợp đồng riêng, không lấy mã từ nhánh đó. Giữ các PR mở.

Nếu có lệnh sai đích lọt tới Writer, dừng nhận phương án, đối chiếu bản lưu, hoàn nguyên commit và chạy lại bộ xác định đích. Không thay schema, prompt hay quyền gọi dịch vụ.

## Đối chiếu A04 và A05

- Trên nền dev, 30/43 ca đầu thất bại. “Thêm cánh hoa” đi nhầm sang bản nháp riêng, “không thay kết thúc” chặn sửa thoại và “cảnh số 2” trả cảnh 1. Sau sửa cả 43 ca đạt. Mở rộng kiểm tra tên cảnh, từ đồng âm, ID cũ và stream v2.
- Chỉ chuẩn hóa bản sao để xác định đích. Giữ nguyên lời yêu cầu gửi Writer. Khi người dùng nêu cảnh khác, trả cảnh đó để xem trước và yêu cầu ID trùng khớp khi gửi.
- Danh sách hoặc khoảng cảnh rõ ràng dùng bản nháp riêng. Lựa chọn “hoặc”, đích mơ hồ và xung đột với cảnh bị loại trừ yêu cầu xác nhận lại.
- Quy tắc không bao phủ mọi cách diễn đạt. Với chữ không dấu, “canh hoa” được hiểu là chi tiết và “canh cuoi” là cảnh cuối. Vẫn cần xem lại đích trước khi tạo phương án.

Refs #353
Refs #725
Refs #356
Refs #803
Refs #894

## Đồng bộ kế hoạch sau #952

- G0 ghi riêng bằng chứng ngoại tuyến #953 và điều kiện chọn bản nghiệm thu sau khi #955 tích hợp chính sách sửa dàn cảnh v2. Giữ nguyên điều kiện sáu ca mới, không ghép kết quả khác chính sách.
- G1 phân biệt kiểm trực tiếp P36, kết quả P37 tại máy và hai lượt trên cùng SHA staging. A–E có 489 dòng cần xem, 30 chặn trước thao tác. Mô phỏng 10 lựa chọn còn 20 chặn ở D. Giữ nguyên thước đo PDF3.
- Sửa liên kết bộ sáu ca golden v1 và giữ nguyên tài liệu lịch sử. G0, G1 chưa đạt. G2 và pilot chưa mở.

## Kiểm tra

Nhánh `docs/muc-gates-p37` vào `dev`, nền `c79c96c5d947787a2057b9299d25d79335f57230`. Dự kiến dưới 250 dòng thay đổi. Chỉ Markdown. RED/GREEN không áp dụng. Không gọi model hoặc triển khai code.

- Kiểm `git diff --check origin/dev...HEAD` và `git diff --numstat origin/dev...HEAD`. Giới hạn 499 dòng thêm và xóa.
- Đối chiếu SHA, các điều kiện G0/G1, số liệu P31 và P35–P37, liên kết, điểm neo và cấu trúc bảng. Không đưa dữ liệu thử hoặc thay đổi local vào PR.

## Thu hồi release hết hạn dù tag đã chuyển sang lượt cùng SHA

Closes #778

[Kế hoạch tổng #774](https://github.com/thomasMinh1995/firstframe-ai/issues/774) · `fix/staging-same-sha-retention` → `dev`

Liên kết tới `docs/plans/staging-capacity-recovery/plan.md` tại head của PR khi có — ___

Sau #777. Chỉ xử lý khác ID có đủ lịch sử, bảo vệ ba SHA tốt, rút đúng thư mục và tag. Bảo toàn ID chưa xong cho #779.

## Bằng chứng cần điền khi triển khai

- Base và head thực, môi trường riêng, xác nhận không nạp cấu hình thật — ___
- Lệnh trước và sau sửa — `python3 -B -m unittest discover -s deploy/staging/tests -p 'test_retention.py'`
- Ca đỏ dự kiến — A đã hết hạn vẫn giữ B, hoặc chứng cứ ID gốc mất khi rút release. Tên ca, SHA và kết quả thực — ___
- Điều kiện xanh — Chỉ thu hồi đúng thư mục và tag đã kiểm, chịu được gián đoạn và thay đổi tham chiếu. Không gỡ ID mất tag ở PR này. Cùng ca, SHA và kết quả thực — ___
- Đối chiếu thêm test_apply.py và test_deploy.py. Bộ test Staging, smoke Compose, Docker, frontend, diff và lý do bỏ qua nếu có — ___
- Trạng thái dry-run, ba SHA phục hồi, pin, ID, dữ liệu và điều kiện dừng — ___
- Dừng apply, giữ bản ghi dở, kiểm pin và khả năng đọc sổ của công cụ trước đó. Chỉ khôi phục từ bản đã thử. Bằng chứng thử phục hồi — ___
- Dự toán 435 dòng. Số dòng thêm + xóa thực tế, tối đa 499, gồm kiểm thử và tài liệu — ___
- Đủ review, CI trên head cuối và điều kiện vận hành theo #776 trước khi merge — ___

Không thay đổi dung lượng. Việc xác nhận trên VM và theo dõi 24 giờ thuộc #774.

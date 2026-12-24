## Thu hồi ảnh mất tag có bằng chứng và kiểm thử Docker cách ly

Closes #779

[Kế hoạch tổng #774](https://github.com/thomasMinh1995/firstframe-ai/issues/774) · `fix/staging-same-sha-orphans` → `dev`

Liên kết tới `docs/plans/staging-capacity-recovery/plan.md` tại head của PR khi có — ___

Sau #778. Đối chiếu và gỡ từng ID có nguồn gốc rõ ràng, kiểm lại khi chạy lặp, cập nhật hướng dẫn vận hành.

## Bằng chứng cần điền khi triển khai

- Base và head thực, môi trường riêng, xác nhận không nạp cấu hình thật — ___
- Lệnh trước và sau sửa — `python3 -B -m unittest discover -s deploy/staging/tests`
- Ca đỏ dự kiến — ID A đã hết hạn còn kẹt, hoặc lượt chạy lại tác động tài nguyên đã an toàn. Tên ca, SHA và kết quả thực — ___
- Điều kiện xanh — Gỡ đúng ID mất tag, giữ ảnh có tham chiếu, dừng khi mất bằng chứng. Không còn thao tác thừa ở lần hai. Có kết quả kiểm thử Docker thật. Cùng ca, SHA và kết quả thực — ___
- Đối chiếu thêm ca Docker thật trên runner riêng và khôi phục từ ba phiên bản đã giữ. Bộ test Staging, smoke Compose, Docker, frontend, diff và lý do bỏ qua nếu có — ___
- Trạng thái dry-run, ba SHA phục hồi, pin, ID, dữ liệu và điều kiện dừng — ___
- Dừng apply và đối chiếu sổ, pin và ID thực. Hoàn nguyên công cụ không tự khôi phục ảnh đã gỡ. Ghi cách phục hồi đã kiểm. Bằng chứng thử phục hồi — ___
- Dự toán 445 dòng. Số dòng thêm + xóa thực tế, tối đa 499, gồm kiểm thử và tài liệu — ___
- Đủ review, CI trên head cuối và điều kiện vận hành theo #776 trước khi merge — ___

Không thay đổi dung lượng. Việc xác nhận trên VM và theo dõi 24 giờ thuộc #774.

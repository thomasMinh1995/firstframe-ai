## Đối chiếu các lần build trùng SHA theo ID ảnh

Closes #777

[Kế hoạch tổng #774](https://github.com/thomasMinh1995/firstframe-ai/issues/774) · `fix/staging-same-sha-inventory` → `dev`

Liên kết tới `docs/plans/staging-capacity-recovery/plan.md` tại head của PR khi có — ___

Giải thích hai lượt cùng SHA, tag đổi ID, ảnh mất tag và trường hợp chưa đủ bằng chứng. Giữ nguyên các quyết định xóa hiện có.

## Bằng chứng cần điền khi triển khai

- Base và head thực, môi trường riêng, xác nhận không nạp cấu hình thật — ___
- Lệnh trước và sau sửa — `python3 -B -m unittest discover -s deploy/staging/tests -p 'test_inventory.py'`
- Ca đỏ dự kiến — Không thấy quan hệ giữa ID cũ của A và tag của B. Tên ca, SHA và kết quả thực — ___
- Điều kiện xanh — Phân loại đúng các lượt, vai trò và trường hợp ID dùng chung. Preview không thay đổi sổ, ảnh, danh sách được xóa hoặc dữ liệu. Cùng ca, SHA và kết quả thực — ___
- Đối chiếu thêm test_cleanup_report.py và test_timer.py. Bộ test Staging, smoke Compose, Docker, frontend, diff và lý do bỏ qua nếu có — ___
- Trạng thái dry-run, ba SHA phục hồi, pin, ID, dữ liệu và điều kiện dừng — ___
- Nếu báo cáo sai, dừng dùng kết quả và đối chiếu với phiên bản đã kiểm. Không chuyển sang áp dụng hành vi mới. Bằng chứng thử phục hồi — ___
- Dự toán cập nhật 450 dòng. Số dòng thêm + xóa thực tế, tối đa 499, gồm kiểm thử và tài liệu — ___
- Đủ review, CI trên head cuối và điều kiện vận hành theo #776 trước khi merge — ___

Không thay đổi dung lượng. Việc xác nhận trên VM và theo dõi 24 giờ thuộc #774.

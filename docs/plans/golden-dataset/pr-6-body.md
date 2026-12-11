Closes #319

## Phạm vi

Cho phép lời thoại giữa các nhịp hành động đã được duyệt. Khóa điểm dừng bằng hành động hoặc câu thoại cuối. Cảnh được duyệt để kể bằng im lặng vẫn giữ lựa chọn đó. Nhịp phối hợp bằng lời xuất hiện thành lời thoại trước khi hai người làm việc cùng nhau.

## Kiểm chứng

Chạy RED/GREEN trên checkout cách ly, so sánh đầu vào Writer đóng băng, đọc lại các mốc và lưu bằng chứng kiểm cuối riêng.

- RED trên dev 47e1631 với 5 ca nhắm đúng chức năng thiếu. GREEN gồm 146 test backend liên quan, 46/46 browser mobile và frontend typecheck, lint, 37 suite, build, git diff --check.
- Ứng viên giữ 12/12 và 11/11 mốc hồi quy, đồng thời sửa điểm cắt ở hai ca phát triển. Lời thêm ở hai ca hồi quy chưa tạo đủ thay đổi phần thân. Cảnh cuối của một ca kiểm riêng vẫn chạm giới hạn ngữ cảnh. Xem báo cáo cặp A/B.
- Trạng thái draft, chờ đủ bằng chứng chọn phiên bản theo plan.

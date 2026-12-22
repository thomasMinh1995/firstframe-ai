# PR 2 · Đo thời gian đến nội dung đầu tiên

P0 · `feat/stream-first-readable` → `dev` · Độc lập · [Bảng p50, p95 và lệnh kiểm](https://github.com/thomasMinh1995/firstframe-ai/blob/feat/stream-first-readable/docs/plans/streaming-ui/pr-2-plan.md)

Đo từng lượt trong Workspace bằng performance.now() và khung hình có nội dung nhìn thấy. Tách lúc nhận dữ liệu, lúc đọc được và kết quả cuối. Đối chiếu mốc lưu qua fixture QA. Bộ thu chỉ bật cục bộ theo yêu cầu, không gửi telemetry và không lưu nội dung, ID hoặc thông tin đăng nhập.

- [x] Đồng hồ giả từ 0 ms, heartbeat 10, progress 50, checkpoint 400, hiện 450 và kết quả 900 trả TTFE 50, TTFRC 450 và tổng 900 ms. Render lại không ghi đè.
- [x] Phân biệt đổi màn, lỗi, hủy và tab ẩn. Thiếu mốc giữ null. Tách từng lượt, TTFT chưa áp dụng.
- [x] Đo 30 lượt mỗi luồng sau làm nóng. TTFRC p95 lần lượt là 50,3 ms cho Story plan, 265 ms cho Góp ý, 225,6 ms cho Viết và sửa, 2452 và 2480,6 ms cho nháp 2 và 6 cảnh. Độ trễ từ lưu tới đọc của nháp còn vượt mục tiêu QA 1 giây.

## Kiểm thử

- Đỏ trên dev `44de81f159` khi chặn critic sau checkpoint. Đã thấy nội dung nhưng thiếu TTFRC. Xanh cùng ca trên Chrome với SQLite tạm và provider giả.
- Đạt typecheck, lint, 48 bộ kiểm frontend, build, diff check, 16/16 ca SI-03 và 56/56 ca mobile (320 và 390 px).
- Tắt bằng cách bỏ khởi tạo `window.__ffStreamMetrics` và tải lại trang. Giữ nguyên polling và giao diện hiện tại.

Tổng 338 dòng thêm và xóa.

Closes #687

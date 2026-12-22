# PR 3 · Tách bộ đọc NDJSON và nhận diện phiên bản

P0 · `feat/stream-event-reader` → `dev` · Sau #688 · [Kế hoạch và kết quả](https://github.com/thomasMinh1995/firstframe-ai/blob/feat/stream-event-reader/docs/plans/streaming-ui/pr-3-plan.md)

Tách xử lý byte, dòng, phiên bản và dọn kết nối vào `streamReader.ts`. Giữ kiểm tra dự án, nguồn, revision, generation và lỗi ngôn ngữ tại `projectsApi.ts`. Giữ v1 mặc định, chưa bật v2 cho người dùng. Sửa lỗi tiêu điểm sau khi nhận khung truyện để Enter gửi đúng một yêu cầu phản hồi.

- [x] UTF-8 cắt từng byte, emoji, CRLF, nhiều dòng, JSON cuối thiếu LF, heartbeat đặt lại hạn im lặng 45 giây, EOF thiếu kết quả, dữ liệu sai và quá trần.
- [x] Kiểm meta theo URL, ID, cảnh, phạm vi và thứ tự trước callback. Không gửi lại POST khi gặp server v1. Không phát trùng hoặc nối dữ liệu sai thứ tự.
- [x] Hủy trước và sau header dọn reader, timer và listener. Phân biệt AbortError, lỗi kết nối và StreamCancelled. Bảo toàn checkpoint v1.

Đỏ trên `3525303296` khi đọc meta hợp lệ. Xanh cùng ca, 49 bộ frontend, typecheck, lint, build, diff check, 16/16 ca SI-03 và 56/56 ca mobile. Đã thử 5 luồng đo thời gian cùng SQLite tạm và provider giả. Đã thử dùng Tab và Enter ở 320, 390 và 1440 px. Cả 9 lượt thử với khung hình chậm đều giữ tiêu điểm. Các lệnh và kết quả chi tiết có trong kế hoạch.

Để tắt v2, giữ tùy chọn mặc định v1. Nếu cần quay lại bộ đọc cũ, hoàn tác PR. Tổng 499 dòng thêm và xóa.

Closes #693

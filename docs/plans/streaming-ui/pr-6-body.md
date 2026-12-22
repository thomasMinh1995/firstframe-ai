# PR 6 · Tra trạng thái và yêu cầu dừng lượt xử lý

P0 · `feat/stream-operation-control` → `dev` · Sau #703 · [Kế hoạch và lệnh kiểm](https://github.com/thomasMinh1995/firstframe-ai/blob/feat/stream-operation-control/docs/plans/streaming-ui/pr-6-plan.md)

Thêm GET `/api/projects/{project_id}/operations/{request_id}` và POST cùng đường dẫn có hậu tố `/cancel`. Lưu khả năng dừng lúc đăng ký. Chỉ worker thử nghiệm nhận lệnh trong PR này. PR 7 sẽ nối hai luồng **Góp ý** và **Viết & sửa**. PR 8 sẽ thêm điều khiển trên giao diện.

- [x] Lệnh lặp trả trạng thái thực. Thử 64 lần dừng đồng thời với lưu qua các kết nối SQLite độc lập. Mỗi lượt chỉ có một kết quả cuối. Có 49 lượt lưu trước và 15 lượt dừng trước.
- [x] Sai chủ, dự án hay mã trả 404. GET và POST không gọi AI, không tính hạn mức và không trả mã xác thực của worker. Lượt đang chạy chưa hỗ trợ dừng trả 409. Nâng cấp bảng cũ không bật dừng ngầm.
- [x] Trong lúc dọn dẹp vẫn là `cancel_requested`. Chỉ chốt `cancelled` khi đã dọn xong. Qua Caddy cục bộ, bộ đọc TypeScript phân biệt `StreamCancelled` và `AbortError`. GET đọc lại được sau mất kết nối. Dọn dẹp lỗi không báo dừng thành công.

Trên `57dab2597b`, 9 ca kiểm thử thất bại vì thiếu API và khả năng dừng. Sau sửa, 381 ca backend liên quan đều đạt, gồm 15 ca điều khiển. Một ca checkpoint từng hết thời gian chờ, sau đó đạt 24/24 lượt kiểm tra bốn biến thể với ngưỡng cũ. Đạt 49 bộ frontend, typecheck, lint, build, diff check, 16 ca SI-03 và 56 ca mobile. Kiểm trên dữ liệu tạm và provider giả, chưa gọi model thật.

Đặt `FIRSTFRAME_STREAM_CANCEL=false` để tắt cho lượt mới. Giữ GET và xử lý lệnh của lượt đã đăng ký. Tổng 488 dòng thêm và xóa.

Closes #702

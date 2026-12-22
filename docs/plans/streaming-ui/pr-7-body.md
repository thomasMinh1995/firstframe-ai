# PR 7 · Dừng Góp ý và Viết & sửa tại điểm an toàn

P0 · `feat/assistant-cancel-worker` → `dev` · Sau #711 · [Kế hoạch và lệnh kiểm](https://github.com/thomasMinh1995/firstframe-ai/blob/feat/assistant-cancel-worker/docs/plans/streaming-ui/pr-7-plan.md)

Hai luồng Trợ lý v2 công bố khả năng `cancel`. Trong lúc provider còn chạy, GET trả `cancel_requested`. Chỉ sau khi worker đã dọn xong, một giao dịch chuyển đúng mục `pending` sang `discarded` và chốt `cancelled`. Lỗi ghi làm giao dịch hoàn tác. PR 8 sẽ thêm nút trong Trợ lý.

- [x] Dừng trước khi gọi model cho 0 lời gọi. Dừng sau đoạn 20/23 chặn nhóm kế. Với provider hỗ trợ đóng luồng, chỉ gọi `close_stream` một lần. Với API đồng bộ, đợi lời gọi trở về rồi chặn kết quả muộn.
- [x] Kiểm hai tab cùng dừng, provider lỗi, mất kết nối và chỉnh dự án trong khi chờ. Giữ nguyên kịch bản, ghi vết và tính usage một lần. Bỏ phương án cũ rồi mở lượt mới không làm lệnh dừng cũ tác động lên lượt mới.
- [x] Lưu trước thì terminal và GET trùng khớp. Dừng trước thì không có kết quả `ready`, không để `pending` chặn lượt kế. Caddy cục bộ trả đúng trạng thái cả khi giữ kết nối và khi ngắt trước xác nhận.

Trên `4d64ac15fd`, bộ mới có 10 ca đỏ và 3 ca xanh. Sau sửa đạt 469 ca backend liên quan. Bổ sung ca cạnh tranh và đóng luồng, đạt 55/55 ca trọng tâm gồm 17 ca trong `test_assistant_cancel.py`. Đạt 49 bộ frontend, typecheck, lint, build, diff check, 16 ca SI-03, 5 luồng đo và 56 ca mobile. 20 tổ hợp client, server và loại lượt đều chỉ gửi một POST tạo và gọi provider đúng một lần.

Đo 30 lượt mỗi luồng sau khởi động bằng TestClient và fixture SI-03. Giữ provider đến khi POST dừng được chấp nhận. Từ lúc nhả provider đến khi nhận xác nhận cuối, p50/p95 là 7,11/19,65 ms với Viết & sửa và 5,62/8,16 ms với Góp ý. Số đo loại trừ thời gian provider bị giữ và thời gian hiển thị UI.

Đặt `FIRSTFRAME_STREAM_CANCEL=false` để ngừng công bố khả năng dừng cho lượt mới. Lượt đã đăng ký giữ nguyên khả năng. Dùng SQLite tạm và provider giả, chưa gọi model thật. Tổng 434 dòng thêm và xóa.

Closes #715

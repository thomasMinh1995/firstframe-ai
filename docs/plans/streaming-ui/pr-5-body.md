# PR 5 · Phát NDJSON v2 theo yêu cầu trong Trợ lý

P0 · `feat/assistant-stream-v2` → `dev` · Sau #696 và #698 · [Kế hoạch và lệnh kiểm](https://github.com/thomasMinh1995/firstframe-ai/blob/feat/assistant-stream-v2/docs/plans/streaming-ui/pr-5-plan.md)

Bật thử Góp ý và Viết và sửa bằng `NEXT_PUBLIC_ASSISTANT_STREAM_V2=true` khi tạo bản build. Mặc định client dùng v1. Chưa công bố dừng hoặc xem trước.

- [x] V1 giữ khung cũ. V2 gửi `meta` đầu tiên, gộp tiến độ khi đầy 32 sự kiện, đánh số liên tục và kết thúc một lần. Qua Caddy cục bộ, meta đến sau 36 ms và heartbeat sau 15,06 giây trước khi nhả provider.
- [x] Mỗi nhóm 8 POST dùng chung mã chỉ gọi provider một lần trong cả 4 lượt thử. Trước khi gửi header, server giữ mã trạng thái HTTP. Sau đó, server chỉ trả lỗi công khai, giữ vị trí xung đột của #690.
- [x] Đóng kết nối trước hoặc sau meta vẫn lưu đúng nguồn, giữ sửa đổi và thao tác bỏ của tác giả. GET khớp kết quả. Cả 12 ca ghép client và server đều chỉ gửi một POST.

Đỏ trên `cca162f1aa` với 6 ca thiếu v2 và trên client cũ thiếu tham số phiên bản. Đạt 327 ca backend gồm 10 ca giao thức, 49 bộ frontend, typecheck, lint, build và diff check. Chrome với provider giả đạt 16/16 ca SI-03, 5 luồng đo và 56/56 ca mobile cho từng chế độ. Chưa gọi model thật.

Quay lui bằng `FIRSTFRAME_ASSISTANT_STREAM_V2=false` cho yêu cầu mới, giữ các lượt đã nhận đến khi hoàn tất. Tổng 497 dòng thêm và xóa.

Closes #701

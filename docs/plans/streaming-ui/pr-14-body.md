# PR 14 · Phát bản xem tạm đúng cảnh qua NDJSON
P0 · `feat/screenplay-preview-events` → `dev` · +479 −20 (499 dòng) · Sau #703 và #748 · [Kế hoạch và lệnh kiểm](https://github.com/thomasMinh1995/firstframe-ai/blob/feat/screenplay-preview-events/docs/plans/streaming-ui/pr-14-plan.md)
- [x] Client nhận khối đầu khi provider giả còn giữ phần sau. Cả lúc này và lúc chặn ngay trước khi lưu, phương án vẫn ở trạng thái `pending`. Kịch bản và lịch sử không đổi. Phát lại không gọi provider lần hai.
- [x] Kiểm đúng lượt, cảnh, phạm vi, nguồn, thứ tự và ID khối khi sửa đoạn. Thu hồi khi đổi nguồn, mất quyền, hủy, sai ngôn ngữ, lỗi kiểm tra hoặc lưu. Giữ các bước kiểm người nói, ý đồ, thời lượng, thứ tự hành động và điều kiện áp dụng.
- [x] Hàng đợi tối đa 32 sự kiện. Khi đầy, phát `preview_invalidated` một lần và giữ sự kiện kết thúc. Server tiếp tục lưu khi client ngắt kết nối. V1, provider đồng bộ và schema dựng cả cảnh giữ đường gọi cũ.

**Kiểm hồi quy** — Trên `0250f46e4f`, `test_block_before_result[ok]` chỉ nhận `meta` và tiến độ. Bộ đọc TypeScript báo `StreamProtocolError` ở khối đầu. Sau sửa, cùng ca nhận khối trước kết quả và đạt 10/10 ca giao thức. Đã bắt và sửa lỗi đọc hàng đợi rỗng và lỗi để lại cảnh sau khi ghi thất bại.\
**Backend** — Đạt 341 ca liên quan. Chạy toàn bộ trên SQLite tạm có 6.024 ca đạt, 1 ca bỏ qua do hợp đồng cũ và 7 cảnh báo Pydantic. Đạt 12/12 ca HTTP giữa TypeScript và FastAPI qua provider giả. Cả 8 lần áp dụng sớm đều trả 409. Không gọi model thật.\
**Frontend** — Đạt typecheck, lint, 50 bộ kiểm, build, kiểm diff, 16/16 SI-03, 5 luồng đo và 56/56 ca mobile ở 320 và 390 px. Khi `pnpm` vượt 20 giây trong `checks-isolation`, chạy lại với Node 24 và pnpm 11.13.1 đã đạt. Lượt `draft6` đầu vượt 12 giây, lượt sau đạt 8,65 giây trên fixture mới. Giữ nguyên ngưỡng.\
**Bật thử** — Client v2 truyền `onPreview`. Server mặc định tắt, cần đủ ba cờ trong kế hoạch và provider hỗ trợ. Nếu sau 5 giây chưa xác định được khả năng, tiếp tục với tiến độ và kết quả. Tắt `FIRSTFRAME_SCREENPLAY_PREVIEW` để quay lui. Phần hiển thị thuộc PR 15–16.\
Closes #747

# PR 12 · Cho phép provider trả từng phần mà vẫn có kết quả chuẩn

P0 · `feat/structured-stream-provider` → `dev` · Sau #689 và #718 · [Kế hoạch và lệnh kiểm](https://github.com/thomasMinh1995/firstframe-ai/blob/feat/structured-stream-provider/docs/plans/streaming-ui/pr-12-plan.md)

- [x] Khi provider hỗ trợ và lượt gọi yêu cầu rõ, callback nhận văn bản đầu tiên trước khi mở chặn kết quả cuối, qua cả hai thứ tự bọc dataset và trace. Giữ nguyên yêu cầu, schema, tham số, ngân sách và thời hạn. Provider cũ và chế độ tắt gọi đồng bộ một lần.
- [x] Chỉ chuyển `ContentDelta` chứa văn bản trả lời vào bộ xử lý nội bộ. Ghi `first_delta_ms` từ lúc gọi provider đến mảnh có chữ đầu tiên và trạng thái cuối. Một bước dataset, một span generation, một kết quả chuẩn và một lần tính mức sử dụng. Không lưu mảnh thô hoặc ghi nội dung ngoại lệ vào trace.
- [x] Hủy trước khi gửi, hủy giữa luồng, hết thời gian, lỗi callback, lỗi provider và sai kiểu kết quả đều được kiểm. Đóng iterator khi đã mở, không tự gọi lại. Đọc đang chặn cần `close_stream` riêng cho yêu cầu và an toàn giữa các luồng để ngắt sớm. Các provider khác phải tuân thủ hạn chót và kiểm tra hủy ở lần đọc kế tiếp.

Trên `4e4b630d87`, 2 ca chờ văn bản đầu tiên thất bại. Sau sửa đạt 18/18. Khi tự review `7c8e7a9e35`, thêm 2 ca cho lỗi đóng luồng bị lộ trong traceback lúc hủy hoặc hết hạn, cả hai đều đỏ. Đã tách việc kiểm tra trạng thái khỏi khối xử lý lỗi gốc. Đạt 20/20 kể cả khi đóng bình thường.
- Đạt 206 ca backend trên nhánh PR, 641 ca trên bản ghép với `c6704fea9d`, Ruff trên 6 tệp Python và mypy trên 2 tệp giao diện và điều khiển. Dùng SQLite và provider giả. Trong 8 đợt, mỗi đợt 8 yêu cầu đồng thời, từng lượt chỉ gọi và đóng iterator một lần, không lẫn dữ liệu.
- Đạt typecheck, lint, 50 bộ frontend, build, kiểm diff, 56/56 ca mobile, 16/16 SI-03 và 5 luồng đo. Đo nháp sáu cảnh từng quá 12 giây khi chạy nhiều bộ kiểm đồng thời. Hai lần chạy lại đạt 4,91 và 5,21 giây với cùng ngưỡng.

Bỏ `FIRSTFRAME_STRUCTURED_STREAM` hoặc đặt `false` để tắt cho lượt mới. Mặc định tắt, v1 và luồng bản nháp giữ nguyên. Chưa nối model thật và chưa phát nội dung ra UI. Tổng 499 dòng thêm và xóa.

Closes #736

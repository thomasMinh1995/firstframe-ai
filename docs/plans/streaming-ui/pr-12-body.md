# PR 12 · Cho phép provider trả từng phần mà vẫn có kết quả chuẩn

P0 · `feat/structured-stream-provider` → `dev` · Sau #689 và #718 · [Kế hoạch và lệnh kiểm](https://github.com/thomasMinh1995/firstframe-ai/blob/feat/structured-stream-provider/docs/plans/streaming-ui/pr-12-plan.md)

- [x] Khi provider hỗ trợ và lượt gọi yêu cầu rõ, callback nhận văn bản đầu tiên trước khi mở chặn kết quả cuối, qua cả hai thứ tự bọc dataset và trace. Giữ nguyên yêu cầu, schema, tham số, ngân sách và thời hạn. Provider cũ và chế độ tắt gọi đồng bộ một lần.
- [x] Chỉ chuyển `ContentDelta` chứa văn bản trả lời vào bộ xử lý nội bộ. Ghi `first_delta_ms` từ lúc gọi provider đến mảnh có chữ đầu tiên và trạng thái cuối. Một bước dataset, một span generation, một kết quả chuẩn và một lần tính mức sử dụng. Không lưu mảnh thô hoặc ghi nội dung ngoại lệ vào trace.
- [x] Hủy trước khi gửi, hủy giữa luồng, hết thời gian, lỗi callback, lỗi provider và sai kiểu kết quả đều được kiểm. Đóng iterator khi đã mở, không tự gọi lại. Đọc đang chặn cần `close_stream` riêng cho yêu cầu và an toàn giữa các luồng để ngắt sớm. Các provider khác phải tuân thủ hạn chót và kiểm tra hủy ở lần đọc kế tiếp.

- Trên `4e4b630d87`, hai ca `test_early_text_then_exactly_one_final` không nhận phần đầu và ba ca đồng bộ đã đạt. Sau sửa, 18/18 ca đạt, gồm kiểm 429 sau khi phát một phần.
- Trên nhánh PR đạt 204 ca liên quan. Trên `fdb16b35b2` đạt 486 ca và trên `c6704fea9d` đạt 207 ca với thay đổi của #739. Ruff đạt trên 6 tệp Python, mypy đạt trên hai tệp giao diện và điều khiển.
- Chạy thêm 8 đợt, mỗi đợt 8 yêu cầu đồng thời, cả 64 lượt chỉ gọi một lần, không lẫn dữ liệu và đóng iterator đúng một lần.
- Trước khi chỉnh khai báo kiểu, thứ tự import và dùng đồng hồ giả cho ca hết hạn, bộ backend đầy đủ đạt 5.860 ca, bỏ qua 1 ca và có 7 cảnh báo Pydantic ở nhóm kết phim ngắn.
- Môi trường cách ly dùng SQLite và provider giả. Đạt typecheck, lint, 50 bộ frontend, build, kiểm diff, 56/56 ca mobile, 16/16 SI-03 và 5 luồng đo. Lần đầu đo nháp sáu cảnh bị quá 12 giây khi chạy đồng thời nhiều bộ kiểm. Chạy lại riêng đạt 4,91 giây, giữ nguyên ngưỡng. Bản ghép sau đó đạt 5,21 giây.

Bỏ `FIRSTFRAME_STRUCTURED_STREAM` hoặc đặt `false` để tắt cho lượt mới. Mặc định tắt, v1 và luồng bản nháp giữ nguyên. Chưa nối model thật và chưa phát nội dung ra UI. Tổng 496 dòng thêm và xóa.

Closes #736

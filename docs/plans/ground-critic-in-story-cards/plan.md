# P0 10 · Dẫn chứng Critic theo thẻ Story Plan

Nâng task 10 từ P1 lên P0 sau [lô sáu phim](../verify-story-to-pdf-p0/staging.md). Refs #356 và #648. Một PR `fix/ground-critic-in-story-cards` vào dev từ `9ac1547aa0a3d7f13adbae0ed453a8b4af79b1cc`, dự kiến 200–360 dòng. Không thay API, dữ liệu tác giả hay model.

## Mục tiêu và giới hạn

Ở ca có PDF, bước evaluation nhận HTTP 200 nhưng kiểm chứng góp ý thất bại với invalid_quote. Khi đọc lại sáu trích dẫn trên đúng bản Story Plan, hai đoạn khớp, ba đoạn chứa dấu thay thế và một đoạn sai dấu. Giữ nguyên kết luận từ phản hồi cũ. Không dùng phép so gần đúng để hợp thức hóa nguồn sai. Không đưa văn bản QA, ID riêng hoặc gói phản hồi vào Git.

| Thứ tự | Thực hiện | Điều kiện đạt |
|---|---|---|
| 10.1 | Tái hiện bằng ví dụ tự viết và đọc lại bản ghi đã có. Tách lỗi nguồn khỏi lỗi transport, schema và lưu. | Có ca đỏ cho cách chọn dẫn chứng mới và cho nhận xét còn dấu thay thế. Chứng minh nguồn cũ sai vẫn bị từ chối. |
| 10.2 | Giới hạn schema của Gemini Developer và Vertex vào các thẻ mà model được thấy. Model trả ID trong draft_quote. Backend lấy nội dung từ đúng ngữ cảnh đang xét trên bản sao. | Mọi lựa chọn có căn cứ phải chỉ đến một thẻ trong card_ids. Căn cứ chính phải đúng ID thẻ chính, kể cả hai thẻ trùng nội dung. Không lấy dữ liệu từ quyết định tác giả. |
| 10.3 | Kiểm nhận xét trước khi hiển thị. Giữ ràng buộc lời thoại, quyền chọn còn mở, thứ tự, điểm cắt và kiểm sửa đề xuất. | Không công bố trích dẫn bịa hoặc bị che, kể cả khi ID hợp lệ. Không tự đổi phán quyết, không ghi đè góp ý tốt hoặc bản nháp. |
| 10.4 | Đổi hướng dẫn song ngữ gắn với dấu vân tay cấu hình và schema. Kiểm góp ý riêng, stream, tạo nháp và checkpoint với transport giả. | Một lượt gửi cho lần đánh giá, không tự thử lại. Phát lại cùng yêu cầu giữ dữ liệu thô. Không ghép bản ghi khác schema hay phiên bản. Qwen giữ hợp đồng cũ. |
| 10.5 | Chạy pytest, typecheck, lint, test, build, mobile 320/390 px, diff và CI. Đọc lại số liệu trước và sau. | Báo tách riêng số ca giả, khả năng phục hồi nguyên văn và chất lượng thực tế. Không tính dữ liệu mô phỏng thành một lượt sinh mới. |

## Rủi ro và khôi phục

Chọn đúng ID bảo đảm nguyên văn, chưa bảo đảm nhận định đúng nghĩa. Giữ bộ kiểm lựa chọn tác giả sau khi tra thẻ. Kiểm ID ngoài phạm vi, thẻ lân cận, phủ định, thoại, câu hỏi và dữ liệu bị cắt. Nếu đổi sai nguồn, tăng lượt gửi hay lộ nội dung riêng, dừng và hoàn tác bằng PR riêng. Kiểm lại theo đúng cấu hình, giữ nháp cũ đọc được.

Ngân sách thực thi là 0 yêu cầu AI và 0 token sinh mới. Dùng SQLite tạm, mock HTTP và bản ghi lưu riêng. Không chạy bù lô đã dừng, không tự đổi billing, không đóng #356 hoặc #648 khi chưa xác nhận chất lượng thực tế.

## Kết quả kiểm tra trước PR

- Trước khi sửa, 19/21 ca đầu tái hiện lỗi. Sau khi thêm kiểm tra bản ghi và dữ liệu bị can thiệp, 25/25 ca mới và 731/731 ca liên quan đạt. Toàn backend có 11.045 ca đạt, 1 bỏ qua, 7 cảnh báo. Frontend đạt typecheck, lint, test, build và 62/62 kiểm tra ở 320 và 390 px.
- Đối chiếu ngoại tuyến trên đúng đầu vào đã lưu của ca 01 và 03. Phản hồi cũ của ca 01 vẫn bị chặn, kể cả khi chỉ thay dẫn chứng bằng ID mà nhận xét còn dấu che. Khi mô phỏng ID hợp lệ cùng nhận xét sạch, backend lấy lại nguyên văn 6/6 dẫn chứng. Ca 03 giữ nguyên 5/5. Không sử dụng lại phản hồi cũ cho yêu cầu đã đổi schema.
- Chưa đo tỷ lệ model chọn đúng thẻ trên staging. Khi có lô QA mới được phép chạy, kiểm riêng ID, độ khớp ý nghĩa, kết quả xuất bản góp ý và số lượt gọi trên cùng phiên bản. Giữ #356 và #648 mở.

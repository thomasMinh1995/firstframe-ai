# Kiểm bằng chứng kéo khóa và nguồn góp ý Story Plan

Refs #725, #356, #353. Nhánh `fix/verify-pull-and-critic-evidence` vào `dev`, nền `031ec0d8`. Chưa chạy staging.

## Phát lại ngoại tuyến

Dùng lô 41 lần gửi trên `4abdf1d2` ngày 30/12. Đối chiếu khóa yêu cầu với hàm `_request_key` và phản hồi đã lưu cho bốn ca công khai. Hai bản nền `4abdf1d2` và `031ec0d8` tái hiện cùng lỗi. Tách phần kiểm bằng phản hồi giả từ lúc yêu cầu hoặc schema thay đổi.

| Ca | Nguyên nhân | Xử lý và giới hạn |
|---|---|---|
| 01 | Cụm chỉ mục đích đứng trước hai lần kéo khiến bộ đếm trả 0. Critic chọn thẻ chính khác thẻ trích. | Chỉ đếm hai thao tác đánh số đúng thứ tự với cùng chủ thể, bộ phận và kết quả mắc kẹt ngay sau từng lần. Hai bản đã lưu đều qua kiểm tra cục bộ. Không có phản hồi đánh giá nghĩa thật cho nhánh mới. |
| 02 | Trích dẫn phụ ngoài danh sách thẻ. Nhận xét còn nêu mã nội bộ và quy một hành động trước câu cuối là vượt điểm cắt. | Chặn nhận xét sai ngay cả khi bỏ mã thẻ nếu câu khóa chỉ xuất hiện một lần và nằm đúng cuối. Giữ trường hợp lặp câu, sai câu hoặc có hành động sau đó để Critic đánh giá. Không ép thêm động tác phụ ngoài brief. |
| 03 | Bản đầu chưa nêu rõ đặt bát trước khi buông. | Tiếp tục chặn bản đầu. Bản tự sửa và phản hồi kiểm nghĩa khớp khóa, qua kiểm tra. |
| 04 | Chỉ dẫn cách cầm chưa xác nhận thỏa thuận. Câu kết lẫn chỉ dẫn cắt hoặc chỉ mô tả mục đích. Thẻ chính không chứng minh sai xưng hô. | Báo cách sửa trong cùng lượt đáp, tách mốc cuối và trạng thái thật. Giữ chặn hai bản cũ. Mô phỏng một lần sửa và đánh giá nghĩa hợp lệ qua kiểm tra. |
| 05–06 | HTTP 503 ở Critic. | Phát lại chuỗi mã lỗi với dữ liệu giả. Mỗi ca giữ một lần lập kế hoạch và giữ nháp, không tạo nhận xét giả. Chưa xác minh dịch vụ đã phục hồi. |

## Giữ nguồn và giới hạn

- Gemini chọn một thẻ qua `draft_quote.card_id`. Các thẻ bổ sung dùng `supporting_card_ids`. Thẻ chính lấy từ chính quyết định được nhận xét. Danh sách căn cứ xưng hô chỉ dùng thẻ được thấy. Các bước kiểm trước khi công bố vẫn áp dụng. Bản ghi cũ có ID mâu thuẫn vẫn bị từ chối.
- Khi chỉ chuyển dạng dữ liệu để mô phỏng, ca 01 và 03 qua kiểm tra. Ca 02 vẫn bị chặn vì lộ mã nội bộ, ca 04 thiếu căn cứ xưng hô. Thử riêng nhận xét đúng nguồn cho bốn ca. Kết quả giả không cho biết chất lượng của lần sinh thật tiếp theo.
- Chính sách cảnh 33. Nháp chính sách 32 vẫn đọc được, không nối lượt cũ bằng cấu hình mới. Không đổi trần gọi hay thêm lượt đánh giá. Nếu hồi quy, giữ thay đổi ngoài staging và kiểm lại bản nền.
- Bộ #704 giữ 12/12 đúng, loại 32/32 sai. BK-07 dùng lại phản hồi cũ đạt 7/7 ở cả hai lượt chính. Nhóm mở rộng 3/4 nhãn như trước, `gate-question` vẫn chưa đúng. Nội dung hai ca riêng và trace nằm ngoài Git.

## Kiểm thử cục bộ

Ba tệp kiểm thử nêu trong kế hoạch có 11 ca trượt và 107 ca đạt trên nền sạch `031ec0d8`. Bản sửa đạt 118/118. Kiểm riêng hai dạng trích dẫn cũ và mới trên đường gọi thường, streaming, khôi phục và đọc dữ liệu đã lưu. Khi mô phỏng đúng thẻ và nội dung hợp lệ cho từng ca công khai, bốn phản hồi đều qua kiểm tra. Chưa xác minh kết quả sinh mới. Giữ các issue mở.

# Đặt lời thoại theo hành động

Refs #319 · Bước 09 của #353 · `fix/align-dialogue-with-scene-actions` → `dev` · nền `4788bc69327d0edd897645aab29338be7c97f5ca`. Một thay đổi dự kiến 360–410 dòng gồm tài liệu và kiểm thử.

1. Khóa đề xuất và hành động của hai ca công khai lượt 26. Chỉ phát lại Writer trên đúng đầu vào, prompt và schema. Kiểm riêng bộ lọc trên cùng các nhịp đã lưu nếu bản hiện tại chặn từ dàn cảnh. Không đổi quyết định trước Writer.
2. Giữ lời đúng tại chỗ. Với lời xin phép đến trễ hoặc nhận xét đến sớm, kiểm nhịp hành động liên quan, người thực hiện, vai và vị trí hợp lệ gần nhất. Không đổi chữ, vượt qua lời khác, lấp chỗ phối hợp bắt buộc, làm mất khoảng lặng chủ ý hay thay câu cuối. Giữ nguyên phần tác giả đã duyệt.
3. Ghi lý do xử lý từng đề xuất theo chỉ số, không lưu thêm nội dung. Dùng lại kiểm thứ tự hiện có. Không đổi model, prompt, schema hay số lần gọi. Đo bằng provider giả và dữ liệu công khai, không truy cập ca kín, không gọi Gemini.

Đạt kiểm kỹ thuật khi các ca đối chứng về đúng/sai vai, phủ định, lặp câu, không có chỗ an toàn, cử chỉ và điểm dừng đều qua. Đối chiếu lại thứ tự, lời khóa và hành động trên đúng hai bản lưu. Bàn giao nhịp kể, thời lượng, PDF cho #804. Chưa coi kết quả ngoại tuyến là nghiệm thu sáu ca.

## Đối chiếu ngoại tuyến

Đã tái tạo bốn yêu cầu Writer của hai phim công khai ở lượt 26 trên mã gốc `e4da84b84`. Đầu vào, prompt và schema đều khớp. Dùng bản đã xác minh để so sánh riêng bộ lọc cảnh hai trên nền và bản sửa. Phân biệt lời bổ sung với lời tác giả đã khóa.

| Phim | Đề xuất | Nền giữ | Giữ tại chỗ | Chuyển | Loại | Ước tính cảnh hai |
|---|---:|---:|---:|---:|---:|---:|
| Chiếc khóa kéo | 5 | 3 | 3 | 0 | 2 | 81 → 81 giây |
| Bát canh để phần | 5 | 0 | 0 | 1 | 4 | 72 → 73 giây |

Cảnh hai của Chiếc khóa kéo giữ cả 11 khối, gồm câu cuối. Ở Bát canh, lời xin phép ở vị trí 5 về vị trí 4, trước khi nhân vật múc canh. Các khối hành động và mốc cắt giữ nguyên. Dàn cảnh lưu còn thiếu bước đặt bát ở cảnh hai nên mã hiện tại chặn trước Writer. Phép thử riêng bộ lọc không thay đổi nhận định đó.

Lời xin phép chỉ chuyển qua chính hành động có cùng chủ thể vừa xảy ra. Nhận xét kết quả chỉ chuyển đến lần chứng minh đầu tiên nếu mọi khoảng xen giữa đều cho phép thoại. Ghi vị trí và lý do từng quyết định vào `dialogue_timing`, không ghi thêm văn bản. Chính sách cảnh 13 ngăn trộn hai cách lọc khi tiếp tục một nháp cũ.

Giữ mở #319 cho lượt đọc ẩn nhãn độc lập, nghiệm thu đầy đủ và phần PDF minh họa. Lượt staging sau #831 đã được bỏ qua theo yêu cầu. Không suy ra điểm v1 mới từ số câu giữ được.

## Kiểm lại sau #834

Nền đã dùng chính sách 12 cho ngữ cảnh hành động. Tăng lên 13 khi đổi cách đặt thoại. Nháp theo chính sách 12 vẫn phải mở được, khi tiếp tục trả 409 và không gửi yêu cầu mới. Giữ các kiểm tra với chính sách cũ hơn.

Trên nền, 9/262 bài trọng tâm trượt, gồm 8 tình huống thoại và một kiểm tra phát hiện nháp chính sách 12. Chạy lại cùng bộ, kiểm thêm test_action_context.py, test_stream_closing_gesture.py và so đúng bản lưu trước khi squash.

# Góp ý Story plan theo đúng ý đồ và nguồn

- Loại `fix`. [Issue #290](https://github.com/thomasMinh1995/firstframe-ai/issues/290) theo dõi phần đối chiếu nguồn và mức chắc chắn trong mục 2.2a của [#96](https://github.com/thomasMinh1995/firstframe-ai/issues/96). Nhánh `fix/feedback-author-intent` từ `dev` tại `492ed01671fa3e8e15a3ffa06a417deb558dba75`. Một PR vào `dev`, dự toán 150–330 dòng thêm và xóa, tối đa 499.
- Dùng lại plan 2.2a và bằng chứng [BK-07](../../evaluations/bk07-quote-target-2026-11-29/README.md). Làm ở critic Story plan, dùng một lượt gọi model và luồng API hiện tại. Trải qua tạo đề xuất, tạo nháp tự động và góp ý bản đã lưu.
- Gửi câu hỏi còn mở riêng với câu trả lời đã chốt. Nhận xét phải phân biệt câu hỏi, sự kiện trong bản thảo, điều cấm, quyền đề xuất và lựa chọn xung đột. Khi chưa đủ căn cứ, giữ phản hồi trung lập và để tác giả quyết định.
- Giữ kiểm tra quote–đích của BK-07. Thêm kiểm tra ở bước công bố để trích dẫn xuất hiện trong lời nhận xét khớp văn bản từ đúng card đã dẫn. Khi check chính còn bất định, không hiện nhận xét dưới dạng điểm yếu. Giữ trường hợp lỗi tiếp nối có căn cứ, tính tương thích của dataset đã ghi và lịch sử đang lưu.

## Kiểm trước và sau

1. RED bằng `pytest tests/test_story_plan_feedback_sources.py` trên dev. Tái hiện phần để mở biến mất khỏi request đánh giá, quote lạc nguồn qua được kiểm tra và nhận định bất định vẫn thành điểm yếu. Dùng SQLite và provider giả, giữ nguyên kỳ vọng khi chạy GREEN.
2. GREEN với ca trên, thêm đối chứng quote đúng, góp ý trung lập và xác nhận nguồn bản lưu. Chạy toàn bộ pytest, chuỗi frontend, diff và bộ trình duyệt mobile ở 320 px, 390 px.
3. Đối chiếu evaluator thực tế với các ca hư cấu đã khóa của BK-07, cùng Qwen 2.5 7B cục bộ, digest và cấu hình. Giữ hai nhánh đầu vào tương đương, ghi cả kết quả sai và lỗi guard. Chạy một lượt cho từng ca/bản, tối đa 14 lượt cho lần đối chiếu đầu. Đọc lời nhận xét, quote và hướng xử lý. Ghi riêng kết quả CI và mức độ đúng của góp ý.
4. Tự review diff trên GitHub, chờ CI trên đúng SHA PR. Ghi rõ phạm vi kỹ thuật đạt và lỗi nội dung còn mở.

## Kết quả

- RED trên `492ed01`: 8 lỗi và 4 đối chứng qua với cùng bộ test. Cả hai đường tạo và góp ý lại bị thiếu câu hỏi còn mở. API cũ cũng chấp nhận trích dẫn bịa, trích dẫn từ lựa chọn tác giả thay cho card, trích dẫn từ card khác và nhận xét chưa chắc nhưng bị trình bày như lỗi.
- GREEN: 12/12 ca API. Khi phản hồi bị chặn, giữ nguyên bản đã lưu, lịch sử và góp ý trước đó. Giữ ca trích dẫn đúng, đề nghị làm rõ và lỗi tiếp nối giữa hai card liền nhau.
- Đối chiếu trực tiếp qua evaluator với Qwen 2.5 7B cục bộ, digest `845dbda0ea48ed749caafd9e6037047aa19acfcfd82e704d7ca97d631a0b697e`, temperature 0,3, num_ctx 16384. Mỗi cấu hình có một lượt trên bảy ca đã khóa. Số phản hồi được phép hiển thị và có nhãn trùng kỳ vọng là 3/7 trên dev, 2/7 trên ứng viên trong PR. Biến thể rút gọn prompt và bổ sung mô tả schema đạt 0/7, đã loại khỏi diff. Không dùng số phản hồi qua guard để kết luận chất lượng viết.
- Ứng viên nhận ra tiết lộ người ăn bánh và hành vi rời bếp, nhưng thiếu hướng sửa hợp lệ. Ca xung đột vẫn bị model xem là phù hợp. Hai ca quyền đề xuất đều qua hợp đồng. Ca câu hỏi chưa được giải đáp bị chặn do các trường đối chiếu thiếu nhất quán. Giữ PR nháp và #96 mở cho tới khi đạt cổng nội dung. Kết quả này kiểm bằng dữ liệu hư cấu, không phải nghiệm thu với người viết.
- Backend 993 test qua và một skip. Suite tập trung trên ứng viên trong PR qua 111 test. Typecheck, lint, 34 bộ test frontend, production build và kiểm diff qua.
- Chrome với fixture SQLite tạm qua bộ đọc nguồn và nhận Story plan ở 320 px, 390 px và 1440×900. Browser mobile qua 46/46. Lượt đầu timeout khi chờ dự án của ca Đổi bước ở 320 px lúc chạy cùng model. Lượt chạy riêng qua với cùng kỳ vọng.

Refs #725
Refs #353

## Phạm vi

Nhánh `fix/outline-obstacle-timing` vào dev, nền `c79c96c5d947787a2057b9299d25d79335f57230`. Theo [kế hoạch phần 16](plan.md). Đối chiếu bối cảnh ánh sáng và kết quả quan sát sau lần thử. Không thay dữ liệu nguồn, prompt hay chính sách thử lại.

## Kiểm tra ngoại tuyến

- Phát lại riêng ca 06 của #353 trên bản ghi `bf83ade4`. Trước sửa, bộ kiểm lấy câu mô tả ánh sáng ban đầu làm mốc trở ngại. Khi xét câu bị động sau lần thử, bộ kiểm bỏ qua phần hệ quả sau “khiến” hoặc “làm cho”, yêu cầu đúng động từ và tên nguồn đầy đủ. Cả hai lượt cùng báo sai thứ tự ở cảnh 1.
- Quy tắc mới chỉ xét lại mốc khi câu ngay sau chuyển động nối đúng vật cản và ánh sáng với hệ quả nhìn thấy trên vật vừa dịch. Chấp nhận tên rút gọn sau khi đã xác định nguồn duy nhất. Giữ kiểm tra người thực hiện, tác động sớm, khả năng đổi vật, phủ định và điểm kết. Không tự thêm diễn tiến.
- Sau sửa, cảnh 1 đạt ở cả hai phản hồi gốc, dữ liệu đã xác thực và đầu vào của bộ kiểm. Cảnh 2 không đổi. Ở lượt đầu, kiểm trực tiếp văn bản thô của cảnh 2 vẫn cần bước chuẩn hóa điểm kết hiện có. Cả hai lượt đạt ở đầu vào thực tế của bộ kiểm cảnh 2.
- Khớp khóa lập kế hoạch, đánh giá và tạo dàn cảnh. Trên nền có #955, khóa yêu cầu sửa đã đổi nên dừng phát lại nền trước khi dùng phản hồi cũ. Sau bản sửa #725, luồng đi tiếp tới `outline_cut_review` ngay sau lần tạo thứ nhất. Dừng trước yêu cầu chưa có bản ghi. Kiểm độc lập lần sửa cũ, không dùng nó làm phản hồi cho bước mới. Chưa xác nhận viết kịch bản, xuất PDF hay nghiệm thu toàn ca.
- Kiểm bằng ví dụ hư cấu, SQLite tạm, tắt dotenv và chặn kết nối mạng khi chạy Python. Với `python -m pytest -q tests/test_obstacle_timing.py tests/test_author_action_sequence.py --tb=short`, trên nền đạt 92/99, sau sửa đạt 99/99. Sáu kiểm thử về mốc trở ngại và một kiểm thử về phiên bản chuyển từ trượt sang đạt. Nháp theo quy tắc 35 vẫn đọc được nhưng không tự nối bằng quy tắc 36.
- Ruff không thêm cảnh báo so với nền trên bốn tệp Python. Không đưa dữ liệu riêng tư vào Git. Đối chứng bằng bản ghi 393bb018 vẫn chặn cảnh 1 thiếu tác động sau lần thử và cảnh 2 thiếu chuyển động của cả vật.
- Frontend cài bằng `npm ci --offline`. Chuỗi `pnpm typecheck && pnpm lint && pnpm test && pnpm build && git diff --check` đạt, gồm 63 bộ kiểm thử.
- Hồi quy 120 tệp liên quan với `python -m pytest -q -n 3 --dist=worksteal --tb=short` đạt 6.204/6.204, bao gồm 99 kiểm thử trên. Bao phủ lập dàn cảnh, thứ tự hành động, điểm cắt, chuyển cảnh, Critic, nháp và bộ giả lập provider.
- `pnpm test:browser:screenplay-mobile` với ứng dụng cục bộ và SQLite tạm đạt 62/62, mỗi kích thước 320 và 390 px đạt 31/31. Chưa chạy lại staging, không gọi Gemini và không thay đổi billing.

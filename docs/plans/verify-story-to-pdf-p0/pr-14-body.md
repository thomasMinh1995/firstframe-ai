Refs #356
Refs #725
Refs #353

## Phạm vi

Nhánh `fix/critic-edit-and-opening` vào dev, nền `393bb0188b62ceb945ab8bca6b913a9082889365`. Theo [kế hoạch phần 15](plan.md). Đối chiếu mã thẻ trong cả nhận xét và đề xuất, kiểm diễn đạt tương đương cho hoạt động mở đầu và giữ yêu cầu chuyển đúng vật. Không thay prompt hay retry.

## Kiểm chứng

- Đầu vào mẫu hư cấu và SQLite tạm, tắt dotenv và chặn kết nối mạng trong kiểm thử Python. Trên nền, `python -m pytest -q tests/test_edit_and_opening.py tests/test_author_action_sequence.py --tb=short` có 9 trượt, 87 đạt. Sau sửa, cùng lệnh đạt 96/96. Đã kiểm nháp theo quy tắc 34 vẫn đọc được và không tự nối sau khi chuyển sang 35.
- #356 tái hiện `invalid_card` trên bản ghi ca 06. Bản sửa hiển thị vị trí khi mã trong cả hai trường trùng với nguồn được chọn và phần giải thích trích đúng cùng đoạn. Giữ nguyên đánh giá chưa đạt, nội dung đề xuất, ràng buộc, một đích sửa và bản ghi gốc. Nguồn bổ trợ không trở thành đích sửa. Cảnh báo về chất lượng vẫn còn vì hành động được đề xuất đã xuất hiện ở phần sau. Không áp dụng đề xuất lên bản thảo.
- Qua 18 lượt phát lại trên 9 phản hồi ca 02, 04 và 06 gồm dữ liệu gốc và đã chuẩn hóa. Khớp khóa Planning và Critic. Không có mã nội bộ trong phần hiển thị ở ca 06.
- #725 khớp khóa tạo dàn cảnh. Hoạt động ở vị trí mở đầu đã được nhận diện. Vẫn phải giữ thứ tự thử trước khi thấy trở ngại ở cảnh 1 và chuyển cả thiết bị ở cảnh 2. Nhấc một bộ phận không đủ căn cứ. Khóa yêu cầu sửa thay đổi nên dừng phát lại ngay tại đây. Không kết luận đã qua bước viết hoặc xuất PDF.
- Hồi quy ngoại tuyến 69 tệp liên quan với `python -m pytest -q -n 3 --dist=worksteal --tb=short` đạt 4.124 kiểm thử. Bộ 96 kiểm thử trên có phần giao và thêm ca tích hợp kiểm thứ tự thử trước trở ngại. Không cộng hai bộ. Ruff không có phát hiện mới khi so với nền.
- Cài từ package-lock bằng `npm ci --offline`, chạy `pnpm typecheck && pnpm lint && pnpm test && pnpm build`. Cả 63 bộ frontend đạt. Đọc nguồn trên trình duyệt cục bộ ở 1440, 390 và 320 px đạt 6/6.
- `pnpm test:browser:screenplay-mobile` với fixture SQLite ở localhost đạt 62/62 trên 320 và 390 px. Chưa chạy lại staging, không gọi Gemini. Giữ billing tắt.

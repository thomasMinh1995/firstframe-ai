## Phạm vi

Khi Writer vượt ngân sách, gửi lại cấu trúc yêu cầu chỉ chứa bản đích, mốc liền trước và các lựa chọn đã lưu của tác giả. Giữ giới hạn yêu cầu bằng byte và ghi kích thước cùng ngân sách của lượt.

## Kiểm chứng

- RED tại dev `8b01981` · Hồi quy cảnh ba trả 422 vì ngữ cảnh lặp.
- GREEN · 46 test trực tiếp, 1027 backend đạt và 1 bỏ qua. Hồi quy cảnh ba giữ mốc và qua giới hạn. Nguồn bắt buộc tự vượt giới hạn vẫn trả 422.
- Kiểm frontend · Typecheck, lint, 37 suite, build và diff. Browser 46/46 ở 320/390 px, SQLite tạm và dotenv tắt.
- Số dòng thêm + xóa · 145

Closes #323

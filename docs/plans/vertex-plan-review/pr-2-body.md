# Đối chiếu từng lựa chọn sau khi Gemini đề xuất sửa đề cương

Closes #630

`fix/gemini-plan-review-constraints` → `dev` · Fix · Sau PR 1 · [Kế hoạch](plan.md) · Dự toán +265 / −55 = 320 dòng.

## Mục tiêu

Hướng dẫn Gemini đánh giá riêng bản gốc và kết quả khi áp dụng một thay đổi tối thiểu. Các lựa chọn không bị thay đổi vẫn cần được xem xét trên toàn bản sau sửa. Giữ nguyên bộ kiểm chứng và thông báo từ PR 1.

- [ ] Đưa chỉ dẫn vào đúng một lần trong đánh giá thẻ tiếng Việt và Anh, cả khi cờ song ngữ bật hoặc tắt. Giữ các nhánh ngoài Gemini và cấu hình triển khai.
- [ ] Không đổi nhãn do model trả, bỏ trích dẫn, xóa đề xuất bắt buộc, hạ lỗi thành nhận xét chung hoặc tự gọi lại. Tôn trọng chặn khi checkpoint cũ không tương thích.
- [ ] Đối chiếu nhãn liên quan nhiều quyết định, trích dẫn sai, xung đột buộc thoại hoặc kéo dài kết phim và ca hợp lệ trên cả hai backend giả lập.

## Bằng chứng cần ghi khi triển khai

- [ ] Ghi SHA sau khi PR 1 được squash, diff thực tế và kết quả các lệnh PR 2 trong [plan](plan.md). RED dự kiến thiếu chỉ dẫn trước/sau khi tắt cờ. GREEN kiểm đủ cả nội dung yêu cầu và hành vi API.
- [ ] Xác nhận cùng số lượt, schema, giới hạn và hành vi mở lại nháp. Chạy hồi quy backend và các bước kiểm frontend, ghi CI và SHA.
- [ ] Chỉ dùng dữ liệu giả lập trong CI. Không nâng cấp billing. Chưa kết luận mức giảm lỗi thực tế khi chưa có phép thử sinh mới được phê duyệt riêng.
- [ ] Nếu có hồi quy, hoàn tác phần chỉ dẫn, giữ chẩn đoán và dữ liệu của PR 1.

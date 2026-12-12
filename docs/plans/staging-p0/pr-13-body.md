Closes #349

Đo Gemini ở riêng bước kiểm dàn cảnh trước khi sửa bộ kiểm trong #350. Dùng lại kết quả cũ đủ điều kiện so sánh để tránh chạy lại cả năm model.

- Nhánh `evaluation/compare-gemini-outline-review` → `dev`. Dự toán 220 dòng. Chờ #343, #348.
- Kiểm `outline_replay` · Chưa có bản chuẩn Gemini → đo ba request trước #350, timeout 180 giây, đối chiếu cũ khi đủ bằng chứng.
- SHA, RED/GREEN, bằng chứng, kiểm giao diện và tổng dòng thực tế sẽ được cập nhật trước khi mở PR.

## Tiêu chí nghiệm thu
### Bản chuẩn cần có trước #350

- [ ] Chạy Gemini trên đúng ba request A/B đã lưu của #343. Đối chiếu hash đầu vào, prompt và schema. Giữ quy tắc kiểm và timeout 180 giây. Không góp ý, sửa tay hay sinh lại dàn cảnh.
- [ ] Ghi kết quả từng request, kể cả lỗi hoặc timeout. Chấm riêng JSON đọc được, schema hợp lệ, lỗi phát hiện đúng, lỗi bỏ sót và dẫn chứng được chấp nhận theo metric v1. Lưu cấu hình, SHA bộ kiểm và liên kết trace, đánh dấu bằng chứng thiếu.
- [ ] Chốt báo cáo ba lượt trước khi thay đổi bộ kiểm. Sau khi phần bắt buộc này vào `dev`, #350 có thể bắt đầu dù chưa đủ dữ liệu đối chiếu từ năm model cũ.

### Đối chiếu mở rộng, không chặn #350

- So với Gemma 4, Qwen 3.5, Qwen 2.5, Ministral 3 và Gemma 3. Dùng báo cáo #344 khi có. Chỉ so trực tiếp khi đầu vào, prompt, schema, quy tắc kiểm và timeout khớp. Ghi cấu hình từng lượt, gồm chế độ suy luận nếu có.
- Ghi rõ kết quả nào thiếu hoặc không tương đương. Không yêu cầu chạy lại cả năm model để hoàn thành phần bắt buộc.

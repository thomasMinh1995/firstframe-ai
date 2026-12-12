Closes #346

Kiểm tra Gemini ngay sau #337 bằng một yêu cầu hư cấu độc lập. Có thể làm song song với phần thiết lập Langfuse và benchmark.

- Nhánh `qa/check-gemini-quota-and-schema` → `dev`. Dự toán 150 dòng. Chờ #337.
- Kiểm `gemini_probe` · Chưa rõ quota → kiểm riêng Gemini bằng một yêu cầu hư cấu có schema trong ngân sách.
- SHA, RED/GREEN, bằng chứng, kiểm giao diện và tổng dòng thực tế sẽ được cập nhật trước khi mở PR.

## Tiêu chí nghiệm thu
- [ ] Xác nhận project dự kiến, trạng thái Gemini API, model ID, quota thực tế theo project và model, điều kiện sử dụng dữ liệu và chi phí. Kiểm riêng hạn mức miễn phí của Gemini và nguồn thanh toán được phép.
- [ ] Thử một yêu cầu hư cấu với schema đại diện của FirstFrame trong ngân sách được phép. Xác thực đầu ra theo schema, ghi model thực dùng, thời gian, token và lỗi nếu có.
- [ ] Ghi giới hạn gọi, cách dừng và điều kiện cần cấp thêm quyền hoặc ngân sách. Nếu chưa đủ điều kiện gọi, ghi rõ lý do và phần chưa xác minh. Không tự bật gói trả phí.

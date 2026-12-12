Closes #347

Cho phép Gemini xử lý các request có cấu trúc qua cùng hợp đồng như các provider hiện có.

- Nhánh `feat/add-gemini-structured-provider` → `dev`. Base `5233e19fc6a28f9234ef4f664292e63c2c6bef58` sau #372. Dự toán 445 dòng. Chỉ dùng phản hồi giả lập.
- Kiểm `gemini_provider` · Chưa hỗ trợ Gemini → giữ hợp đồng, lỗi schema, timeout và 429.
- SHA, RED/GREEN, bằng chứng, kiểm giao diện và tổng dòng thực tế sẽ được cập nhật trước khi mở PR.

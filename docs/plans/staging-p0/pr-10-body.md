Closes #346

Xác định phương thức truy cập Gemini khả dụng với ngân sách staging trước khi tích hợp.

- Nhánh `qa/check-gemini-quota-and-schema` → `dev`. Dự toán 150 dòng.
- Kiểm `gemini_probe` · Chưa rõ khả dụng → xác nhận quota, billing, model và một request hư cấu.
- SHA, RED/GREEN, bằng chứng, kiểm giao diện và tổng dòng thực tế sẽ được cập nhật trước khi mở PR.

# Trả mã lỗi ổn định qua HTTP và stream

Closes #___

Giai đoạn 1 · [Công việc 03](giai-doan-1.md) · `feat/localizable-api-errors` → `dev` · nền thực hiện `___` · sau PR 02 · dự toán 410 dòng.

Thêm mã và tham số an toàn ở biên API, dùng chung cho lỗi HTTP và sự kiện NDJSON. Giữ detail, 401/403/409/413/422/429/5xx và Retry-After. Giữ kín dữ liệu đầu vào khi trả lỗi. Phạm vi chính gồm app/main.py, api/routes/projects.py, api/ai_usage.py, api/request_body.py.

- Kiểm thử theo [quy ước](giai-doan-1.md) — P · test_ui_error_codes.py mới, test_projects.py, test_request_body_limit.py, test_authentication.py.
- **RED dự kiến** — Cùng lỗi chọn tiếng qua HTTP và stream thiếu mã nhất quán, lỗi giới hạn mất hướng xử lý.
- **GREEN cần đạt** — Cùng nguyên nhân trả cùng mã. Client cũ đọc được detail. Lỗi không biết có mã chung, không lộ prompt, không đổi số lần gọi.
- [ ] Bằng chứng `___` · [kiểm tra chung](plan.md) `___` · thực tế `+___ / −___`, tổng ≤ 499 · tự rà soát và xác nhận CI trên SHA `___`.

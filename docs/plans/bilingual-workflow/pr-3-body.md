# Trả mã lỗi ổn định qua HTTP và stream

Closes #522

Giai đoạn 1 · [Công việc 03](giai-doan-1.md) · `feat/localizable-api-errors` → `dev` · nền thực hiện `d48142e2b1c8f72a9e6d7eb1f48b4e26e240726a` · sau PR 02 · dự toán 410 dòng.

Thêm mã và tham số an toàn ở biên API, dùng chung cho lỗi HTTP và sự kiện NDJSON. Giữ detail, 401/403/409/413/422/429/5xx và Retry-After. Giữ kín dữ liệu đầu vào khi trả lỗi. Phạm vi chính gồm app/main.py, api/routes/projects.py, api/ai_usage.py, api/request_body.py.

- Kiểm thử theo [quy ước](giai-doan-1.md) — P · test_ui_error_codes.py mới, test_projects.py, test_request_body_limit.py, test_authentication.py.
- **RED dự kiến** — Cùng lỗi chọn tiếng qua HTTP và stream thiếu mã nhất quán, lỗi giới hạn mất hướng xử lý.
- **GREEN cần đạt** — Cùng nguyên nhân trả cùng mã. Client cũ đọc được detail. Lỗi không biết có mã chung, không lộ prompt, không đổi số lần gọi.
- [x] RED với `tests/test_ui_error_codes.py` trên API e418782, ba trường hợp thiếu `code`. GREEN 81 ca đích, xác minh mã HTTP và stream nhất quán, giữ Retry-After và detail.run. `/api/generate` giữ nguyên JSON cho lỗi nhà cung cấp cũ và thêm mã qua header X-FirstFrame-Error.
- [x] Đã chạy `pnpm typecheck && pnpm lint && pnpm test && pnpm build && git diff --check` trong worktree cách ly, không nạp .env. Đã chạy toàn bộ `python -m pytest -q` trong backend với SQLite tạm. Tổng +133 / −12. Xem SHA và kiểm tra CI tại PR.

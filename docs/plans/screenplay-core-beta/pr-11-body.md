# PR 11 — HA-02 backend

Tạo ảnh phác qua stream từ snapshot HA-01. Tác giả xem thử rồi giữ hoặc bỏ ảnh qua API có kiểm quyền.

- Nhánh `feat/ff-sb-11-scene-image-generation`, base `dev`, merge **squash**.
- Phụ thuộc PR 10 và Auth 1–3. Tái dùng MFLUX local, timeout model 180 giây.
- Tổng additions + deletions thực ___ (<500, gồm test và docs).
- RED/GREEN cùng ca stream của chủ dự án. Xác nhận checkpoint HA-01, prompt lấy hành động M3 đã lưu và PNG đọc được.
- Bằng chứng RED trên dev (SHA/lệnh/lỗi hoặc N/A có lý do): ___
- GREEN cùng test/assertions (SHA/lệnh/kết quả): ___
- `pnpm typecheck && pnpm lint && pnpm test && pnpm build && git diff --check` trong frontend: ___
- Kết quả backend, quyền A/B, lỗi NDJSON, replay, nguồn đã đổi và hồi quy M2 ___
- Môi trường SQLite/ảnh tạm, checkout sạch, dotenv tắt và giới hạn smoke model thật ___
- Cách đọc lại lượt đã ghi và xử lý lỗi hoặc pending ___

Closes #___

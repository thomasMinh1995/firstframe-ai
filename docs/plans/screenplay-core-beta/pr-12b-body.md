# PR 12B — HA-02 frontend

Tạo một ảnh từ cảnh đã lưu qua stream. Tác giả vẫn đổi cảnh, viết và lưu trong lúc đợi.

- Nhánh `feat/ff-sb-12-screenplay-image-generation`, base `dev`, squash merge.
- Phụ thuộc PR 12A đã merge.
- Tổng additions + deletions thực ___ (<500, gồm test và docs).
- RED trên dev sau 12A, SHA/lệnh/lỗi ___
- GREEN cùng ca lưu trước khi tạo, đổi cảnh và lưu chữ trước khi stream kết thúc ___
- Kết quả `409` vì revision ảnh, xung đột chữ từ tab khác và mất phản hồi `PUT` ___
- Kết quả mất stream, tra lại lượt và số lần gửi POST ___
- `pnpm typecheck && pnpm lint && pnpm test && pnpm build && git diff --check` ___
- Bằng chứng SQLite/ảnh tạm, checkout sạch, dotenv tắt và giới hạn model thật ___

Closes #___

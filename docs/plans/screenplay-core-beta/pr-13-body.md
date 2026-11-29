# PR 13 — HA-03 bản đọc

Đọc kèm ảnh M3 đã giữ khớp snapshot kịch bản. Lưu ID ảnh cùng bản đã chọn để đọc lại đúng nguồn.

- Nhánh `feat/ff-sb-13-illustrated-reader`, base `dev`, squash merge.
- Phụ thuộc PR 12B đã merge.
- Tổng additions + deletions thực ___ (<500, gồm test và docs).
- RED trên dev cho GET đối chiếu ảnh và map lúc chọn nguồn, SHA/lệnh/lỗi ___
- GREEN cùng ca đúng snapshot, thứ tự cảnh/thoại và ảnh thiếu ___
- Kết quả revision đổi sau xem trước, đọc lại map đã đóng băng và dự án cũ ___
- `pnpm typecheck && pnpm lint && pnpm test && pnpm build && git diff --check` ___
- Kết quả backend/browser, quyền PNG và hồi quy PDF chữ ___
- Bằng chứng SQLite/ảnh tạm, checkout sạch và dotenv tắt ___

Closes #___

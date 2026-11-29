# PR 10 — HA-01

Chuẩn bị hợp đồng nguồn ảnh từ snapshot cảnh kịch bản đã lưu.

- Nhánh `fix/screenplay-image-source`, base `dev`, merge **squash**.
- Phụ thuộc PR 1 và Auth 1–3 đã merge. Kiểm thử API với SQLite tạm phải đạt trước khi mở PR.
- Phạm vi/dự toán: tối đa 450 dòng; tổng additions + deletions thực: ___ (<500, gồm test/docs/lockfile).
- Hoàn tất khi snapshot giữ đúng cảnh và nội dung đã lưu, phát hiện bản kịch bản đã sửa, và hồi quy ảnh M2/PDF chữ đạt.
- Ca mới về capture và đối chiếu snapshot phải RED trên `dev`, GREEN trên nhánh HA-01. Dùng kết quả hồi quy riêng cho quyền A/B, revision cũ và ảnh/PDF.
- Bằng chứng RED trên dev (SHA/lệnh/lỗi hoặc N/A có lý do): ___
- GREEN cùng test/assertions (SHA/lệnh/kết quả): ___
- `pnpm typecheck && pnpm lint && pnpm test && pnpm build && git diff --check` trong frontend: ___
- Kết quả backend và hồi quy quyền A/B, revision cũ, ảnh M2/PDF chữ: ___
- Bằng chứng dùng API thật, SQLite/ảnh tạm, checkout sạch và `PYTHON_DOTENV_DISABLED=1`: ___
- Khác biệt người dùng thấy và cách khôi phục khi lỗi: ___

Closes #___

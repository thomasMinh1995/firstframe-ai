# PR 10 — HA-01

Đóng băng kịch bản đã lưu cùng revision và ID cảnh để HA-02 lấy đúng nguồn minh họa. Ảnh M2 vẫn gắn với dàn cảnh gốc.

- Nhánh `codex/ff-sb-10-screenplay-image-source`, base `dev`, squash merge.
- Phụ thuộc auth/phân quyền và lớp lưu trữ, fixture Postgres local trên dev. SHA và bằng chứng đạt kiểm thử ___
- Tổng additions + deletions ___ (<500, gồm code/test/docs/lockfile).
- RED trên dev cùng test và SHA ___
- GREEN sau sửa cùng test và SHA ___
- `pnpm typecheck && pnpm lint && pnpm test && pnpm build && git diff --check` ___
- Hồi quy backend và nguồn ảnh M2/kịch bản/PDF ___
- Môi trường cách ly với dotenv tắt và Postgres local riêng ___
- Điểm kiểm tra trước merge gồm base dev, SHA head và CI đạt ___

Closes #___

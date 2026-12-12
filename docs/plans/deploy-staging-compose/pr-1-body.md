## Phạm vi

Đóng gói Next.js, FastAPI và Caddy để triển khai staging từ `dev`, với SQLite trên Persistent Disk và Google Login qua HTTPS.

Closes #335. Nghiệm thu trực tuyến được ghi ở #152.

## Kiểm chứng

- RED trên `d173a28`. Smoke test dừng tại `docker compose config` vì bản dev chưa có `compose.staging.yaml`.
- GREEN trên Docker Desktop với dữ liệu tạm. Web và health trả 200 qua TLS, API chưa đăng nhập trả 401. Đọc lại dự án SQLite thành công sau khi tạo lại backend.
- `pnpm typecheck && pnpm lint && pnpm test && pnpm build && git diff --check` đạt, gồm 37 bộ test. Cú pháp shell và actionlint đạt.
- 371 dòng thêm, 0 dòng xóa.

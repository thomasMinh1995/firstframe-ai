Closes #345

Đã kiểm HTTPS, thư viện bằng hai tài khoản Google thật, hai revision và phục hồi SQLite trên VM. Thêm test cách ly cho phân quyền, PDF và checkpoint sau restore.

- Nhánh `qa/verify-staging-access-and-recovery` → `dev`. Base `0a4d84a1de8ce01ff0ce681ab5b8ffa0b0241825`. Tổng 117 dòng.
- Checkout sạch, tắt dotenv, SQLite tạm, dữ liệu hư cấu. Không đưa khóa hoặc dữ liệu tài khoản vào Git.
- Backend chạy `python -m pytest -q tests/test_staging_recovery.py`. Test mới đã đạt trên dev với UID hư cấu. Không sửa runtime. Tổng 30/30 khi chạy thêm `tests/test_authentication.py tests/test_project_ownership.py tests/test_sqlite_recovery.py`. Ruff đạt trên các tệp Python mới.
- Frontend chạy `pnpm typecheck && pnpm lint && pnpm test && pnpm build && git diff --check` thành công.
- Đối chiếu `git diff --check origin/dev...HEAD` và `git diff --numstat origin/dev...HEAD`.
- [Hướng dẫn và bằng chứng](https://github.com/thomasMinh1995/firstframe-ai/blob/qa/verify-staging-access-and-recovery/docs/testing/staging-recovery.md).

## Còn chờ nghiệm thu

Với cùng URL thư viện, B không thấy dự án của A. Cần xác minh quyền sửa và tải PDF trực tiếp bằng hai tài khoản thật, cùng khôi phục checkpoint trên VM. SQLite staging hiện có 0 lượt nháp.

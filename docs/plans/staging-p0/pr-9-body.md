Closes #345

Kiểm hai phiên Google thường trên API staging thật và phục hồi SQLite vào thư mục tạm. Không đổi runtime hay cấu hình đăng nhập.

- Nhánh `qa/verify-staging-access-and-recovery` → `dev`. Base `0a4d84a1de8ce01ff0ce681ab5b8ffa0b0241825`. Tổng 313 dòng.
- Checkout sạch, tắt dotenv, SQLite tạm, dữ liệu hư cấu. Không đưa khóa hoặc dữ liệu tài khoản vào Git.
- Backend chạy `python -m pytest -q tests/test_staging_recovery.py`. Test mới đã đạt trên dev với UID hư cấu. Không sửa runtime. Khi thêm kiểm thử diễn tập, 2 test mới đỏ do thiếu `scripts.staging_recovery`. Sau sửa 3/3 đạt, tổng 32/32 khi chạy thêm `tests/test_authentication.py tests/test_project_ownership.py tests/test_sqlite_recovery.py`. Ruff đạt trên các tệp Python mới.
- Frontend chạy `pnpm typecheck && pnpm lint && pnpm test && pnpm build && git diff --check` thành công.
- Đối chiếu `git diff --check origin/dev...HEAD` và `git diff --numstat origin/dev...HEAD`.
- [Hướng dẫn và bằng chứng](https://github.com/thomasMinh1995/firstframe-ai/blob/qa/verify-staging-access-and-recovery/docs/testing/staging-recovery.md).

## Nghiệm thu

Đã kiểm A → B → A trên API staging. A tải PDF 37.493 byte. B nhận 404 khi đọc, sửa và tải cùng bản. A giữ revision 7, bản chọn và SHA-256 PDF. Bản phục hồi SQLite trên VM khớp dữ liệu gốc cùng hai mốc lưu thủ công. Đã kiểm cấu hình và image rollback, không đổi release.

AI đang tắt trên VM. Phần khôi phục `draft_runs` tự động chỉ được kiểm với fixture cách ly. Sẽ kiểm thêm khi chạy #352.

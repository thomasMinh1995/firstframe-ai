Closes #338

Đã khởi tạo project Hobby tại Tokyo, tắt tùy chọn AI và giữ nguyên lịch sử local. Thêm công cụ QA gửi một span, đọc lại ID và nhãn.

- Nhánh `infra/provision-staging-langfuse` → `dev`. Base `0a4d84a1de8ce01ff0ce681ab5b8ffa0b0241825`. Tổng 150 dòng.
- Checkout sạch, tắt dotenv, SQLite tạm, dữ liệu hư cấu. Không đưa khóa hoặc dữ liệu tài khoản vào Git.
- Backend chạy `python -m pytest -q tests/test_langfuse_setup.py`. Hai test đỏ vì chưa có công cụ `scripts.langfuse_setup`. Sau sửa 2/2 đạt. Ruff đạt trên các tệp Python mới.
- Frontend chạy `pnpm typecheck && pnpm lint && pnpm test && pnpm build && git diff --check` thành công.
- Đối chiếu `git diff --check origin/dev...HEAD` và `git diff --numstat origin/dev...HEAD`.
- [Hướng dẫn và bằng chứng](https://github.com/thomasMinh1995/firstframe-ai/blob/infra/provision-staging-langfuse/docs/testing/langfuse-setup.md).

## Còn chờ nghiệm thu

Chưa cấp cặp khóa riêng và chưa đọc lại trace thật. Chưa đủ điều kiện bắt đầu #339.

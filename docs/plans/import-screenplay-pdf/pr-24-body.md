Refs #894

## P24 · Đầu trang, chân trang và revision

- fix/pdf-page-margins → dev, nền 9d68fe56f0a7d8b81e5a5becda89a1f93c6b3e0b. Dự toán 130–260 dòng. Tiêu chí trong `docs/plans/import-screenplay-pdf/p19-p28.md`.
- Đỏ trên P22 với `node tests/pdf-layout.cjs` và `pdf-review.cjs` trong `pnpm test`. Kiểm chân trang x of y, revision thay số, tên sát mép, thoại lặp, ngoại lệ, bìa và trang đầu có cảnh.
- Frontend · `pnpm typecheck && pnpm lint && pnpm test && pnpm build && git diff --check`. Kiểm Chrome với cờ nhập PDF và SQLite QA tạm.
- Backend · `PYTHON_DOTENV_DISABLED=1 AUTH_MODE=local python -m pytest -q tests/test_*pdf*.py tests/test_screenplay_import*.py`. Kiểm worker với 24 + 6 mẫu và đối chiếu 5 PDF trên máy.
- Không gọi AI, không thay schema hay tự xác nhận lưu. Hoàn tác PR nếu mất nguồn, gán tên từ đầu trang hoặc bỏ thoại.
- Head, diff, kết quả và giới hạn · ___

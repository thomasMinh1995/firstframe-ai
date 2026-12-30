Refs #894

## P22 · Ranh giới cảnh theo ngữ cảnh

- fix/pdf-scene-boundaries → dev, nền 4abdf1d2631b772646149a755520cb1238920a6b. Dự toán 150–320 dòng. Tiêu chí trong `docs/plans/import-screenplay-pdf/p19-p28.md`.
- Đỏ trên P21 với `node tests/pdf-dialogue.cjs` (lời gọi thành cảnh) và `node tests/pdf-layout.cjs` (ký hiệu trước tiền tố). Sau sửa, đúng từng vị trí, giữ hai cảnh trùng tên, báo mã chưa khớp ngay cả khi tổng bằng nhau.
- Frontend · `pnpm typecheck && pnpm lint && pnpm test && pnpm build && git diff --check` trên checkout cách ly. Chrome với cờ ngôn ngữ và nhập PDF, kiểm bàn phím và bước xác nhận bằng SQLite QA.
- Backend · `PYTHON_DOTENV_DISABLED=1 AUTH_MODE=local python -m pytest -q tests/test_*pdf*.py tests/test_screenplay_import*.py`. Kiểm lại 24 + 6 mẫu qua worker và đối chiếu 296 mốc theo tọa độ trên máy.
- Không gọi AI, không đổi API, không deploy. Hoàn tác PR nếu mất chữ hoặc lẫn lời thoại với đầu cảnh.
- Head, diff, kết quả và giới hạn · ___

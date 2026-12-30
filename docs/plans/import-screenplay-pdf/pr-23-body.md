Refs #894

## P23 · Người nói, chỉ dẫn và thoại qua trang

- fix/pdf-dialogue-cues → dev, nền `e9fdc33cda1699c82ba8c4c2fa92e0647f2e9f7b`. Dự toán 240–440 dòng. [Kế hoạch và tiêu chí](docs/plans/import-screenplay-pdf/p19-p28.md).
- Đỏ trên P24 với `PDF_STRICT=1 node tests/pdf-reader.browser.cjs`. VI-2 và EN-2 mất lượt, mỗi mẫu đúng 1/2 người nói. Thử `pdf-dialogue.cjs`, `pdf-review.cjs` trên cùng SHA trước và sau sửa.
- Kiểm `pnpm typecheck && pnpm lint && pnpm test && pnpm build && git diff --check`. Kiểm Chrome với worker PDF cục bộ, đủ 24 + 6 mẫu, giao diện Việt và Anh, bàn phím, 320, 390 và 1440 px.
- Backend · `PYTHON_DOTENV_DISABLED=1 AUTH_MODE=local python -m pytest -q tests/test_*pdf*.py tests/test_screenplay_import*.py`. Dùng SQLite QA tạm để lưu và mở lại sau xác nhận.
- Đối chiếu A–E cục bộ, kiểm từng vị trí trong 249 dòng (LỚN), lượt qua trang 85–86, đổi vai, hoàn tác, chỉ dẫn, người nói do tác giả sửa và trường hợp phải chặn. Không gửi bản thảo, không gọi AI hoặc đổi schema.
- Dừng và hoàn tác PR nếu mất chữ, nối sai người hoặc bản lưu khác bản duyệt. Kiểm lại mẫu và đường lưu khi khôi phục.
- Head, diff, kết quả và giới hạn · ___

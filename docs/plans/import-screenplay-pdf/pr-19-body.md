Refs #894

## P19 · Đo nền PDF tiếng Việt, tiếng Anh và song ngữ

- feat/pdf-import-bilingual-cases → dev, nền 9b0d8481658ec5514a9a9b8ecdf43ac6df2e2435. Dự toán 330–475 dòng.
- Sáu mẫu tự viết tách khỏi 24 PDF cũ. Chỉ thay bộ đo và tài liệu, không sửa parser, không dùng bản thảo thật, không gọi AI.
- Backend · PYTHON_DOTENV_DISABLED=1 python -m pytest -q tests/test_pdf_import_corpus.py. Đỏ khi thiếu ca mới, xanh khi chấm được cả lỗi mất và thêm cảnh cùng số lượng.
- Frontend · pnpm typecheck && pnpm lint && pnpm test && pnpm build && git diff --check. Chạy pdf-reader.browser.cjs với bộ PDF tổng hợp mới sinh và worker cục bộ.
- SHA, diff, kết quả và giới hạn · ___

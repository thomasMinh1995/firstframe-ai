Refs #894

## P20 + P21 · Tách mã lề và nhận đầu cảnh VI/EN

- fix/pdf-bilingual-headings → dev, nền bcf7de1eb495d2588578096933e402ef098122d6. Dự toán 220–360 dòng. Tiêu chí trong `docs/plans/import-screenplay-pdf/p19-p28.md`.
- Đỏ trên P19 với `node tests/pdf-layout.cjs` khi dấu chấm sát địa điểm. Kiểm cả cột mã, chữ ghép, khoảng trắng rộng, số thuộc nội dung và duyệt trước lưu.
- Frontend · `pnpm typecheck && pnpm lint && pnpm test && pnpm build && git diff --check`. Bật cờ UI song ngữ, nhập kịch bản và PDF ở bản build QA.
- Backend · `PYTHON_DOTENV_DISABLED=1 AUTH_MODE=local python -m pytest -q tests/test_*pdf*.py tests/test_screenplay_import*.py`.
- Chrome · `pdf-reader.browser.cjs` với 24 + 6 PDF tự viết, chạy thêm `PDF_STRICT=1`. Kiểm `pdf-import.browser.cjs`, `pdf-navigation.browser.cjs` và `pnpm test:browser:screenplay-mobile` với dữ liệu thử cách ly.
- Không gọi AI, không sửa schema, không triển khai staging. Hoàn tác PR nếu mất chữ hoặc đổi cấu trúc khi đổi ngôn ngữ.
- Head, diff, kết quả và giới hạn · ___

Refs #894

## P31 · Giảm cảnh báo dư khi đọc thoại

- `fix/pdf-dialogue-review-flags` → `dev`, nền `f67ebf25283139fc1cee6516381ed00dab1c7164`. Dự toán 100–200 dòng.
- Từ `frontend`, trước và sau từng sửa đổi chạy `node tests/pdf-vni.cjs` và `node tests/pdf-dialogue.cjs`. Trước sửa, vùng VNI rõ còn cờ do trùng phông, tên và lời đầu vắt trang còn cờ dù đúng cột. Sau sửa, kiểm từng vị trí bỏ cờ ở hai nhóm này. Giữ cờ cho các đối chứng mơ hồ.
- Dùng `python -m scripts.pdf_import_corpus "$PDF_CASES"` từ `backend` với thư mục tạm. Đối chiếu 24 mẫu P01, 6 mẫu P19, hai bản cùng trang, bộ 26 PDF, A–E ngoại tuyến. Đo lại độc lập sau bước bảng mã và bước ngắt trang.
- Chạy `pnpm typecheck && pnpm lint && pnpm test && pnpm build && git diff --check` cùng bộ kiểm tra Chrome cho PDF và SQLite cách ly.
- Head, diff và bằng chứng từng bước · ___
- Hồi quy, giới hạn, điều kiện dừng và bước tiếp · ___

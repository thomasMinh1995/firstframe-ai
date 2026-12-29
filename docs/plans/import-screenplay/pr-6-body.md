Refs #874

## [Import 6/13] Tạo dự án có nguồn và kịch bản v1 từ bản nhập đã duyệt

- feat/import-project → dev, nền e0c060f4e2454cea6dbf6805a196c493313f940d. Dự toán 270–390 dòng.
- Đỏ → xanh trên checkout cách ly · `python -m pytest -q tests/test_screenplay_import*.py`. Thiếu ánh xạ → biên tập, lịch sử và PDF từ bản nhập, không cần brief.
- Kiểm frontend · `pnpm typecheck && pnpm lint && pnpm test && pnpm build && git diff --check`.
- Số dòng, kết quả và phạm vi nghiệm thu · ___
- Không gọi AI hoặc bật tính năng trên môi trường dùng chung.

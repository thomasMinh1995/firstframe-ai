## Báo đúng trạng thái khi dàn cảnh bị chặn trước Writer

Closes #463 · `fix/report-blocked-draft-outline-accurately` → dev `f48e52e9104db582077e7209760753f4466f76f9` · Dự kiến 380 dòng.

Tách khung lưu tạm khỏi dàn cảnh có nội dung ở tổng quan, thẻ và trình đọc. Lỗi kiểm điểm dừng chỉ hiện số cảnh hợp lệ cùng hướng xử lý, không công bố văn bản từ provider. Chặn phát lại cùng câu trả lời đã bị loại, giữ luồng tiếp tục sau 503. Không mời xuất PDF khi chưa có kịch bản.

- `pnpm test && pnpm run test:browser:screenplay-mobile`. Backend `python -m pytest -q tests/test_draft_outline_status.py` trượt 8/10 trước sửa, sau đạt 10/10 và 54 bài liên quan. Toàn backend 2.934 đạt, bỏ qua một bài lịch sử, 7 cảnh báo. Kiểm trạng thái frontend và Chrome tái hiện dàn cảnh rỗng trước sửa, sau đạt 39 bộ frontend và 50/50 mobile.
- Checkout riêng, tắt dotenv, dữ liệu và SQLite tạm. Frontend đạt `pnpm typecheck && pnpm lint && pnpm test && pnpm build && git diff --check`. Kiểm luồng kịch bản ở 320 và 390 px đạt 50/50.
- Kiểm `node tests/draft-reader-screenplay-typography.browser.cjs` với fixture. Dùng Tab, Enter, Space từ điều hướng tới tổng quan, thẻ và trình đọc ở 320, 390 và 1440 px. Focus 3 px, tương phản focus 6,47:1 và thông báo lỗi 6,75:1. Bài kiểm 300 giây từng đọc trước POST tạo lại dàn cảnh. SQLite đã lưu đúng. Chờ POST 200, đối chiếu ID mới và giữ mọi kỳ vọng cũ.
- Kiểm `git diff --check origin/dev...HEAD` và `git diff --numstat origin/dev...HEAD`. Tổng 292 dòng thay đổi (thêm 273, xóa 19). Soát diff GitHub và CI ở đúng head trước khi squash.

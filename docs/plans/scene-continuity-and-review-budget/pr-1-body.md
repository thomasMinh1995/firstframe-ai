## Giữ vị trí đạo cụ đã chốt qua Story Plan và dàn cảnh

Refs #352 · `fix/keep-locked-prop-state-through-outline` → dev `d10b022a3798ea9afe0828740aeb3982ea76cd2a` · Dự toán 390 dòng.

Giữ vị trí đạo cụ mà tác giả xác nhận xuyên suốt. Bổ sung phía còn thiếu ở mở đầu và dàn cảnh sinh mới trước khi kiểm. Không sửa bản đã lưu. Chặn lời phủ định, việc đổi phía và di chuyển trái brief kể cả ở nhịp nối. Giữ cảnh lân cận và câu khóa.

- `python -B -m pytest -q tests/test_locked_prop_location.py` · Trước sửa 27/43 trượt về vị trí, sau sửa 43/43 đạt.
- `python -B -m pytest -q` · Backend đạt 3.122 bài, bỏ qua 1 bài lịch sử. Checkout sạch, tắt dotenv, SQLite và dataset tạm.
- Khi phát lại hai phản hồi có sẵn trên yêu cầu mới, va-li giữ đúng phía trong ngay từ đầu và không thêm hành động sau câu hỏi. Hai cảnh Cúc áo và cảnh 2 Khóa kéo giữ nguyên. Đối chiếu này tách khỏi điểm sinh mới.
- `npm ci` và `pnpm typecheck && pnpm lint && pnpm test && pnpm build && git diff --check` đạt. Chrome với fixture ở 320 và 390 px đạt 50/50.
- `git diff --check origin/dev...HEAD` và `git diff --numstat origin/dev...HEAD` · 383 dòng thay đổi, thêm 383, xóa 0. Đối chiếu lại trên GitHub trước khi squash.
- Chờ nghiệm thu staging trước khi dùng `Closes #352`. Giữ Gemini không gắn billing.

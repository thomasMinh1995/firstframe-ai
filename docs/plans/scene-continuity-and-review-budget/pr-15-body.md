## Không yêu cầu nhịp nối khi mọi cảnh đã khóa điểm cắt

Refs #352 · `fix/omit-transitions-at-locked-scene-cuts` → dev `cb58c290165a6db36123252a9fa9903ef0d31176` · Dự toán 208 dòng.

Giảm một chỗ có thể buộc sinh lại cảnh tốt. Với dàn cảnh tiếng Việt có thời lượng, số cảnh cố định, mỗi cảnh trước đã có mốc dừng và câu cuối đã chốt, không yêu cầu Gemini viết thêm nhịp sau cảnh. Vẫn từ chối trường thừa có nội dung và vẫn chạy bộ kiểm hành động, nguồn dẫn, người nói và điểm cắt. Giữ nguyên hợp đồng dàn cảnh mở, chỉnh lẻ và các provider khác.

- `python -B -m pytest -q tests/test_direct_cut_generation.py` · Đỏ 6/13 trên nền dev. Sau sửa đạt 13/13 và 398/398 bài liên quan.
- `python -B -m pytest -q` · Backend đạt 3.858 bài và bỏ qua 1 bài lịch sử. Checkout sạch, tắt dotenv, SQLite và dataset tạm.
- Đối chứng ngoại tuyến cb58c29. Dùng phản hồi đầu của hai dàn cảnh, bỏ trường không còn yêu cầu, mô phỏng kiểm cắt không nêu lỗi. Giữ mọi trường hành động của ứng viên đầu sau chuẩn hóa. Khóa kéo đi từ hai lượt sinh có phản hồi xuống một, Cúc áo giữ một. Không suy ra số lần gọi trên staging từ giả lập này.
- `npm ci` và `pnpm typecheck && pnpm lint && pnpm test && pnpm build && git diff --check` đạt. Chrome với fixture ở 320 và 390 px đạt 50/50.
- `git diff --check origin/dev...HEAD` và `git diff --numstat origin/dev...HEAD` · 205 dòng thay đổi, thêm 204, xóa 1. Đối chiếu lại trên GitHub trước khi squash.
- Chờ nghiệm thu staging trước khi dùng `Closes #352`. Giữ Gemini không gắn billing.

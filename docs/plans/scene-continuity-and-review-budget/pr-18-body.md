## Ghép phần phối hợp theo đúng tên đạo cụ trước khi có kết quả

Refs #297 · `fix/ground-support-in-the-named-object` → dev `9bc6e8897f8bcfc24688b6cce4c65cac0410e82b` · Dự toán 355 dòng.

Ghép phần tham gia vào công việc trước khi có kết quả. Đối chiếu tên vật đầy đủ với tên gọi ngắn và phần đã chạm. Giữ nguyên cách diễn đạt của hành động. Gộp một lần kéo đồng thời khi đúng người và cùng vật. Kiểm lại lựa chọn của tác giả trước khi bàn giao sang dàn cảnh. Không đổi prompt, schema hoặc tăng số lần gọi Gemini.

- `python -B -m pytest -q tests/test_support_object_phrases.py` · Đỏ 55/88 trên nền dev. Sau sửa đạt 88/88 và 1.475/1.475 bài liên quan.
- `python -B -m pytest -q` · Backend đạt 4.157 bài, bỏ qua 1 bài lịch sử. Checkout sạch, tắt dotenv, SQLite và dataset tạm.
- Đối chiếu ngoại tuyến hai đầu ra planning của 3d7b71c đã khớp băm Langfuse. Mai giữ mép vải trước lần thử chung duy nhất. Huy giữ vạt áo sơ mi trong lúc mẹ khâu cúc. Chín phần khác của từng plan không đổi. Thử riêng với dàn cảnh cũ và bộ rà mô phỏng để kiểm vị trí hành động và 4 mốc dừng. Cần nghiệm thu bằng lượt sinh mới.
- `npm ci` và `pnpm typecheck && pnpm lint && pnpm test && pnpm build && git diff --check` đạt. Chrome với fixture ở 320 và 390 px đạt 50/50.
- `git diff --check origin/dev...HEAD` và `git diff --numstat origin/dev...HEAD` · 286 dòng thay đổi, thêm 279, xóa 7. Đối chiếu lại trên GitHub trước khi squash.
- Chờ nghiệm thu staging trước khi dùng `Closes #297`. Giữ Gemini không gắn billing.

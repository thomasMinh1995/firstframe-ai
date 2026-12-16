## Dùng đúng thẻ nguồn và phân biệt lời kể với thoại

Refs #356 · `fix/ground-critic-in-exact-cards-and-author-intent` → dev `6cd6caf89eda8f0ba999131f9d904b6d95eb134c` · Dự toán 360 dòng.

Đưa từng câu của bản thảo vào đúng một thẻ Gemini. Giữ thứ tự và đối chiếu trích dẫn với nguồn đầy đủ ở server. Tách hướng dẫn xưng hô của Qwen theo quyết định liên quan. Chặn nhận xét suy diễn từ lời kể và chặn nhãn giữ kín khi có lời tự nhận trực tiếp. Không tự đổi thẻ để hợp thức hóa nhận xét.

- `python -B -m pytest -q tests/test_critic_card_alignment.py` · Đỏ 14/29, sau sửa đạt 29/29 và 131/131 bài liên quan.
- `python -B -m pytest -q` · Backend đạt 3.151 bài, bỏ qua 1 bài lịch sử. Checkout sạch, tắt dotenv, SQLite và dataset tạm.
- Qwen 3.5 9B cục bộ chạy BK-07 hai lần, mỗi lần đạt 7/7 nhãn và 7/7 nội dung. Mở rộng đạt 3/4, một câu hỏi còn mở bị xếp uncertain. Hệ thống loại câu hỏi lặp trong phần đề xuất. Phát lại 18 phản hồi qua API trên bản cuối cho cùng kết quả. Hai phản hồi Gemini cũ vẫn bị chặn vì sai thẻ. Chờ kiểm sinh mới trên staging.
- `npm ci` và `pnpm typecheck && pnpm lint && pnpm test && pnpm build && git diff --check` đạt. Chrome với fixture ở 320 và 390 px đạt 50/50.
- `git diff --check origin/dev...HEAD` và `git diff --numstat origin/dev...HEAD` · 226 dòng thay đổi, thêm 208, xóa 18. Đối chiếu lại trên GitHub trước khi squash.
- Chờ nghiệm thu staging trước khi dùng `Closes #356`. Giữ Gemini không gắn billing.

Lần đầu 49/50 bài mobile khi chạy cùng mô hình cục bộ. Bài tiến độ ở 320 px vượt 10 giây. Chạy lại toàn bộ trên fixture mới, giữ nguyên thời hạn.

## Chặn đề xuất kể thêm sau câu kết dù Critic tự đánh giá là hợp lệ

Refs #356 · `fix/check-critic-suggestions-against-the-final-cut` → dev `2a52cd4e252ec7a79b5e451fef1940ed3e2276f4` · Dự toán 245 dòng.

Bảo vệ câu cuối đã khóa khi Critic tự báo góp ý phù hợp. Đọc ràng buộc của tác giả, câu thoại và thẻ đích trước khi công bố. Từ chối yêu cầu thêm diễn biến sau mốc dù xuất hiện trong nhận xét. Cho phép bỏ nhịp thừa, kể trước câu cuối hoặc góp ý cho một câu hỏi khác. Dùng chung cách nhận diện câu đã chốt với Writer, kiểm tại chỗ và không gọi thêm mô hình.

- `python -B -m pytest -q tests/test_critic_final_cut.py` · Đỏ 49/85 trên nền dev. Sau sửa đạt 85/85 và 448/448 bài liên quan.
- `python -B -m pytest -q` · Backend đạt 3.943 bài, bỏ qua 1 bài lịch sử. Checkout sạch, tắt dotenv, SQLite và dataset tạm.
- Đối chứng ngoại tuyến cb58c29, sáu dẫn chứng khớp. Phản hồi thật vốn bị chặn. Đổi riêng năm nhãn tự đánh giá thành aligned làm lọt một góp ý sau câu kết trên nền cũ. Sau sửa cả hai trường hợp bị chặn. Hai lượt BK-07 vẫn đạt 7/7 mỗi lượt, nhóm mở rộng giữ 3/4.
- `npm ci` và `pnpm typecheck && pnpm lint && pnpm test && pnpm build && git diff --check` đạt. Chrome với fixture ở 320 và 390 px đạt 50/50.
- `git diff --check origin/dev...HEAD` và `git diff --numstat origin/dev...HEAD` · 240 dòng thay đổi, thêm 229, xóa 11. Đối chiếu lại trên GitHub trước khi squash.
- Chờ nghiệm thu staging trước khi dùng `Closes #356`. Giữ Gemini không gắn billing.

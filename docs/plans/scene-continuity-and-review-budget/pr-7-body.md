## Giữ đối chiếu có căn cứ khi đề xuất vượt quyền tác giả

Refs #356 · `fix/keep-evidenced-critic-checks-without-unsafe-advice` → dev `0e8a3585ec622cb877254ed09e6657ec8eda880d` · Dự toán 380 dòng.

Sau khi kiểm đủ nguồn và quyết định, nếu nhận xét của Gemini có trích dẫn và còn chưa chắc thì bỏ lời chỉ đạo khỏi phần hiển thị. Giữ nhận xét trung lập và kiểm lại đầu ra. Không đổi dữ liệu gốc. Bản tự động chờ tác giả duyệt được lưu trước khi dừng, bỏ qua Critic và không mời thử lại do lỗi 503 cũ.

- `python -B -m pytest -q tests/test_critic_optional_advice.py` · Đỏ 9/29 bài trên nền trước sửa. Sau sửa đạt 29/29 và 250/250 bài liên quan, gồm thử lại sau 503, kiểm thẻ con, góp ý bắt buộc và bản chờ duyệt.
- `python -B -m pytest -q` · Backend đạt 3.358 bài, bỏ qua 1 bài lịch sử. Checkout sạch, tắt dotenv, SQLite và dataset tạm.
- Phát lại hai phản hồi đã lưu trên 732b99a. Giữ một nhận xét chưa rõ có nguồn, không gợi ý thêm thoại. Tiếp tục từ chối bản trích sai nguồn. Phiên chờ duyệt dừng sau phân tích và kế hoạch, chưa gọi Critic.
- `npm ci` và `pnpm typecheck && pnpm lint && pnpm test && pnpm build && git diff --check` đạt. Chrome với fixture ở 320 và 390 px đạt 50/50.
- `git diff --check origin/dev...HEAD` và `git diff --numstat origin/dev...HEAD` · 261 dòng thay đổi, thêm 248, xóa 13. Đối chiếu lại trên GitHub trước khi squash.
- Chờ nghiệm thu staging trước khi dùng `Closes #356`. Giữ Gemini không gắn billing.
- Chrome cục bộ với phản hồi đã lưu trên SQLite tạm ở 320 × 900, 390 × 900 và 1280 × 900. Kiểm cả hai chế độ tiến độ. Chỉ dùng Tab, Enter và Space để mở nháp, đổi chế độ, đọc kế hoạch và quay lại đúng nút. Viền focus 3 px, không tràn ngang, không còn nút thử lại hay gửi thêm yêu cầu.

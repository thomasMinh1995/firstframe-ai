## Ghép đóng góp của người con ngay trong việc hai người đang làm

Refs #297 · `fix/keep-shared-actions-at-their-story-beat` → dev `a19433f9c5245daa220a2064d8db7f3d1cd62212` · Dự toán 410 dòng.

Giữ hành động của người con ngay lúc người kia đang làm việc, trước lần thử hoặc đặt lại đồ đã sửa. Ràng buộc theo vai, công việc, vật đang giữ và chỗ đặt. Không suy thêm việc nếu người, vật hoặc trình tự không khớp. Tại dàn cảnh mới, chỉ khôi phục hành động đã có trong kế hoạch khi xác định được đúng một lần khâu, cùng vật và chưa có người hỗ trợ trên trang. Không ghi đè cảnh đã giữ.

- `python -B -m pytest -q tests/test_simultaneous_support.py` · Đỏ 57/79 trên bản nền, sau sửa đạt 79/79 và 481/481 bài liên quan, gồm kiểm cả đường đi từ kế hoạch sang Critic và dàn cảnh.
- `python -B -m pytest -q` · Backend đạt 3.583 bài, bỏ qua 1 bài lịch sử. Checkout sạch, tắt dotenv, SQLite và dataset tạm.
- Phát lại ngoại tuyến hai phản hồi thật trên 01b38bb. Mai giữ vải đồng thời lúc ba chà, trước khi thử chung. Huy đỡ vạt khi mẹ đang khâu, trước thắt nút và đặt áo. Dàn cảnh dùng bản nguồn đã ghép lại, prompt và schema giữ nguyên. Kiểm tới lúc chuẩn bị gửi kiểm mốc cắt, cần sinh mới để kết luận.
- `npm ci` và `pnpm typecheck && pnpm lint && pnpm test && pnpm build && git diff --check` đạt. Chrome với fixture ở 320 và 390 px đạt 50/50.
- `git diff --check origin/dev...HEAD` và `git diff --numstat origin/dev...HEAD` · 375 dòng thay đổi, thêm 360, xóa 15. Đối chiếu lại trên GitHub trước khi squash.
- Chờ nghiệm thu staging trước khi dùng `Closes #297`. Giữ Gemini không gắn billing.

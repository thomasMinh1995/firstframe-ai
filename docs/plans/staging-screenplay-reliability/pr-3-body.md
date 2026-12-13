Closes #356

## Đối chiếu góp ý Critic với lựa chọn tác giả và đúng phiên bản

- `fix/ground-story-plan-feedback-in-author-choices` → dev ở SHA `17ec3f8a898d73ec08a3698fcb8eaa2279b282de`, dự toán 319 dòng. Thực tế 279 dòng.
- Phần dùng chung của #356. Giữ lại nguồn của từng phiên bản, tách câu hỏi chưa có đáp án khỏi lựa chọn đã chốt. Từ chối trích sai card, phê bình thiếu căn cứ, tự quyết thay tác giả và đề xuất ép thoại khi brief đã chốt im lặng hoặc cho phép bỏ thoại. Câu hỏi, góp ý bỏ lời và đề nghị đúng brief vẫn được chấp nhận. Không thay dữ liệu lịch sử.
- Đỏ trên dev bằng `python -m pytest -q tests/test_critic_author_choices.py` với 13 lỗi trong 25 ca. Xanh trên nhánh đạt 25/25 cùng kỳ vọng. Đã đối chiếu tình huống chọn nhầm trích dẫn, tự gắn nhãn đề nghị an toàn, nêu điều chưa rõ như lỗi và không truyền các câu hỏi còn mở.
- Giới hạn kiểm thoại tự động ở chỉ dẫn rõ nghĩa cho toàn phim và đối chiếu nguyên văn phần trích. Không thay thế việc đọc ngữ nghĩa. Bản thử chuyển #291 cho thấy lỗi trích dẫn, chọn card và tự mâu thuẫn giữa hai trường của Qwen. PR tiếp theo kiểm riêng Qwen, chưa nghiệm thu #356 hay hợp nhất #291.
- Trong checkout sạch ở thư mục tạm, xác minh không có dotenv hoặc DB thật, đặt `PYTHON_DOTENV_DISABLED=1`. Dùng SQLite và fixture QA riêng. `python -m pytest -p no:cacheprovider -q -rs` đạt 1399, bỏ qua 1 hợp đồng cũ chỉ chạy ở e5198db, 7 cảnh báo.
- Frontend dùng `npm ci --prefer-offline --no-audit --no-fund`, sau đó `pnpm typecheck && pnpm lint && pnpm test && pnpm build && git diff --check` đạt 37 suite. Kiểm trình duyệt 320 và 390 px đạt 48/48. Bỏ hai thay đổi tự sinh của Next. Kiểm `git diff --check origin/dev...HEAD` và `git diff --numstat origin/dev...HEAD` trước khi đẩy nhánh.

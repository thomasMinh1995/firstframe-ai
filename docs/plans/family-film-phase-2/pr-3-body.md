## Truyền mục tiêu 120–420 giây từ Chất liệu đến PDF

Closes #406

`feat/support-two-to-seven-minute-briefs` → dev tại `1b3e9c6906c374043035645c2dbe0c8bae759b47`. Gộp phần nhập và xuất trong cùng PR vì dùng chung bộ đọc và kiểm xuyên suốt. Giữ #385 nháp, Gemini không gắn billing.

- Nhập một số hoặc khoảng, để trống theo brief. Khóa mốc đã chọn khi tiếp tục. Chuyển bản cũ vào lịch sử, xác nhận trước khi tạo dàn cảnh mới. PDF lấy mục tiêu từ phiên bản đã chọn. Chỉ gửi số giây và số cảnh hợp lệ vào trace, không tự suy thời lượng diễn.
- RED → GREEN trong checkout sạch với dotenv tắt và SQLite tạm. Từ backend chạy `python -m pytest -q tests/test_duration_handoff.py tests/test_screenplay_duration.py` trên dev có 23 lỗi, 6 đạt. Sau sửa 29/29 đạt. 112 kiểm thử liên quan đạt. `python -m pytest -q` đạt 2.588, bỏ qua 1 ca lịch sử, 7 cảnh báo. Đã sửa lỗi chặn nhầm kịch bản cũ chỉ lưu thời lượng trong nguồn.
- Từ frontend chạy `pnpm typecheck && pnpm lint && pnpm test && pnpm build && git diff --check` đạt 39 bộ. `npm run test:browser:screenplay-mobile` đạt 50/50. Trên 320 và 390 px dùng Tab và Enter qua tên, ngôn ngữ và thời lượng. Chặn 421, lưu 240, sửa 240-300, mở lại, hủy và xác nhận tạo dàn cảnh. Tỷ lệ tương phản của chữ 15,08, hướng dẫn 5,95, viền 3,74 và focus 5,66 so với 1.
- [GIF và ảnh](https://github.com/thomasMinh1995/firstframe-ai/blob/feat/support-two-to-seven-minute-briefs/docs/plans/family-film-phase-2/plan.md). Đã kiểm dữ liệu trace bằng fixture cho luồng từng bước và tự động. Chờ triển khai để xác minh Langfuse thực trên VM.
- Kiểm `git diff --check origin/dev...HEAD` và `git diff --numstat origin/dev...HEAD`. Tổng 473 (+418, −55) dòng.

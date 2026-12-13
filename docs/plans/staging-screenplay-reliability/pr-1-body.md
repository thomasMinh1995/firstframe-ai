Closes #353

## Giữ checkpoint và cho tiếp tục khi Gemini xác nhận 503

- `fix/resume-staging-drafts-after-gemini-unavailable` → dev ở SHA `a9b0148e5b3e50bae71145ae366fbd8da5283960`, dự toán 340 dòng. Thực tế 293 dòng.
- Sửa một phần #353. Giữ lịch sử mỗi lần gọi và chỉ cho người dùng tiếp tục sau HTTP 503 có đúng mã và trạng thái UNAVAILABLE của Gemini. Giữ hạn mức, bản đã lưu và chặn kết quả mơ hồ. Critic dùng lại Story Plan. Trace staging chỉ thêm mã 503, không đưa thông báo của nhà cung cấp lên Langfuse.
- Không tự gửi lại yêu cầu. Góp ý cuối kịch bản vẫn có thể kết thúc với cảnh báo. Báo cáo sáu ca và quyết định nghiệm thu thuộc #385.
- Trên dev, `python -m pytest -q tests/test_draft_unavailable.py` trượt 8, đạt 5. Các ca xác nhận 503 vẫn bị khóa, lần 2 không gửi được, cảnh 2 và Critic không tiếp tục được. Cùng 13 kiểm thử đạt sau sửa, có kiểm giới hạn hai lần lỗi, giữ nguyên cảnh 1 và che nội dung nhạy cảm.
- Trong checkout sạch ở thư mục tạm, xác minh không có dotenv hoặc DB thật, đặt `PYTHON_DOTENV_DISABLED=1`. Dùng SQLite và fixture QA riêng. `python -m pytest -p no:cacheprovider -q -rs` đạt 1328, bỏ qua 1 hợp đồng cũ chỉ chạy ở e5198db, 7 cảnh báo.
- Frontend dùng `npm ci --prefer-offline --no-audit --no-fund`, sau đó `pnpm typecheck && pnpm lint && pnpm test && pnpm build && git diff --check` đạt 37 suite. Kiểm trình duyệt 320 và 390 px đạt 48/48. Bỏ hai thay đổi tự sinh của Next. Kiểm `git diff --check origin/dev...HEAD` và `git diff --numstat origin/dev...HEAD` trước khi đẩy nhánh.

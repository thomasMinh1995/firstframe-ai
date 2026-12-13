Closes #357

## Kiểm chuyển động thực và mốc dừng trước khi giữ lại từng cảnh

- `fix/verify-performed-actions-before-reusing-scenes` → dev ở SHA `34706294dd72610efe033ea3934c7d36a35b45e6`, dự toán 440 dòng. Thực tế 325 dòng.
- Nhận ra động tác đặt trong câu ghép khi chỉ có một người, giữ nhịp trước đó. Phát hiện lặp mốc khi tên bị mất dấu. Kiểm đúng vị trí rời đi và cách gọi tắt người duy nhất đã nêu ở câu liền trước.
- Khi thử lại, chỉ đổi tiếp xúc lặp thành động tác chuẩn bị nếu ngay trước câu kết chính xác và không còn hành động nối theo. Không đổi cảnh đã giữ. Có thêm hành động thì từ chối.
- `python -m pytest -q tests/test_performed_action_handoff.py` trên nền trên trượt 36, đạt 34. Bản sửa trước khi thu hẹp làm mất đuôi câu trong 8 kiểm tra bổ sung. Sau sửa đạt 70/70 trên cùng bộ cuối.
- Phát lại dàn cảnh đã lưu cho thấy không còn gọi sửa thừa ở cảnh mở của Chậu húng, từ chối bản sửa sai và kiểm lại chuyển động sau khi ghép. Lời xin phép và thoại phối hợp còn ở phần 10. Chờ đợt sinh mới và đối chiếu Langfuse trong #385.
- Trong checkout sạch ở thư mục tạm, xác minh không có dotenv hoặc DB thật, đặt `PYTHON_DOTENV_DISABLED=1`. Dùng SQLite và fixture QA riêng. `python -m pytest -p no:cacheprovider -q -rs` đạt 1818, bỏ qua 1 hợp đồng cũ chỉ chạy ở e5198db, 7 cảnh báo.
- Frontend dùng `npm ci --prefer-offline --no-audit --no-fund`, sau đó `pnpm typecheck && pnpm lint && pnpm test && pnpm build && git diff --check` đạt 37 suite. Kiểm trình duyệt 320 và 390 px đạt 48/48. Bỏ hai thay đổi tự sinh của Next. Kiểm `git diff --check origin/dev...HEAD` và `git diff --numstat origin/dev...HEAD` trước khi đẩy nhánh.

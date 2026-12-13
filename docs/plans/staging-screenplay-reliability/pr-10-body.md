Closes #357

## Đặt lời xin phép và đối đáp đúng lúc nhân vật thực hiện hành động

- `fix/align-spoken-cues-with-approved-actions` → dev ở SHA `6800eb50e76c98cd16f6deccbaffa54ec58e967e`, dự toán 480 dòng. Thực tế 474 dòng.
- Dàn cảnh kiểm thời điểm đề nghị, đồng ý, bắt đầu việc và tín hiệu dừng. Phân biệt hành động thực với dự định hoặc lời kể. Chỉ giữ lại cảnh đạt, kiểm lại toàn bộ sau khi ghép. Nếu tác giả đặt sự đồng ý từ cảnh trước, yêu cầu thực hiện ngay tại đó và không buộc đồng ý thêm lần nữa.
- Writer tách hai câu nói rõ người ra khỏi hành động, giữ cử chỉ và vị trí trước lúc phối hợp. Cách làm có thể do người đáp đề xuất. Chỉ giới hạn một lượt khi brief yêu cầu. Giữ nguyên cảnh im lặng. Không nới khâu kiểm thứ tự hay điểm cắt.
- `python -m pytest -q tests/test_dialogue_before_action.py` trên nền trên trượt 53/96. Sau sửa đạt 96/96. Đã sửa chặn nhầm nguồn cũ khi đọc lại, trùng lời đề nghị, nhầm lời kể với phát ngôn và bỏ sót đối đáp khác. Bộ liên quan đạt 695 kiểm tra.
- Phát lại Chậu húng với dữ liệu cũ giữ cử chỉ trước hai lời, đúng người rồi mới đếm và chuyển. Tách được hai cảnh lỗi khác nhau trong cùng một ca hồi quy. 17 yêu cầu Writer dựng lại cục bộ, lớn nhất 8.018/12.000 byte. Đây là kiểm lại dữ liệu cũ, đợi sinh mới và đối chiếu Langfuse trong #385.
- Trong checkout sạch ở thư mục tạm, xác minh không có dotenv hoặc DB thật, đặt `PYTHON_DOTENV_DISABLED=1`. Dùng SQLite và fixture QA riêng. `python -m pytest -p no:cacheprovider -q -rs` đạt 1914, bỏ qua 1 hợp đồng cũ chỉ chạy ở e5198db, 7 cảnh báo.
- Frontend dùng `npm ci --prefer-offline --no-audit --no-fund`, sau đó `pnpm typecheck && pnpm lint && pnpm test && pnpm build && git diff --check` đạt 37 suite. Kiểm trình duyệt 320 và 390 px đạt 48/48. Bỏ hai thay đổi tự sinh của Next. Kiểm `git diff --check origin/dev...HEAD` và `git diff --numstat origin/dev...HEAD` trước khi đẩy nhánh.

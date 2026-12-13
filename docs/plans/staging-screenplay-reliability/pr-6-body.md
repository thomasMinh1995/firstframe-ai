Closes #357

## Đặt lời thoại và khoảng lặng đúng vai trước hành động đã duyệt

- `fix/place-dialogue-at-approved-action-beats` → dev ở SHA `54ba06a4e957f3eb084590ee3510172f3f661fb0`, dự toán 462 dòng. Thực tế 490 dòng.
- Mở khoảng đối đáp khi cả hai có mặt. Giữ khoảng lặng có chủ đích, yêu cầu xin phép đang chờ, đoạn đang thu và đúng người nói câu cuối. Thỏa thuận bắt buộc cần hai vai theo thứ tự trước khi chuyển vật. Loại lời tùy chọn sai nhịp hoặc khiến yêu cầu vượt ngân sách ngữ cảnh.
- Đỏ ở nền trên với `python -m pytest -p no:cacheprovider -q -rs tests/test_scene_dialogue_timing.py` có 54 lỗi và 6 ca đạt. Thiếu đối đáp nếu không có từ nối, chấp nhận từ chối thay cho đồng thuận và có thể đổi vai ở câu khóa.
- Xanh cùng lệnh 60/60. Thử dựng 17 yêu cầu từ các dàn cảnh cũ, kích thước lớn nhất 7.586 trên 12.000 byte. Kiểm bộ điều khiển QA ngoại tuyến 7/7, checksum của 4 brief công khai và 2 brief riêng khớp.
- Chỉ nhận diện một số mẫu tiếng Việt. Không suy ra chất lượng kịch bản hay thời lượng từ test. Đọc diễn thử, kiểm 6 ca và đối chiếu Langfuse trên bản deploy qua #385, giữ nháp khi chưa đạt.
- Trong checkout sạch ở thư mục tạm, xác minh không có dotenv hoặc DB thật, đặt `PYTHON_DOTENV_DISABLED=1`. Dùng SQLite và fixture QA riêng. `python -m pytest -p no:cacheprovider -q -rs` đạt 1536, bỏ qua 1 hợp đồng cũ chỉ chạy ở e5198db, 7 cảnh báo.
- Frontend dùng `npm ci --prefer-offline --no-audit --no-fund`, sau đó `pnpm typecheck && pnpm lint && pnpm test && pnpm build && git diff --check` đạt 37 suite. Kiểm trình duyệt 320 và 390 px đạt 48/48. Bỏ hai thay đổi tự sinh của Next. Kiểm `git diff --check origin/dev...HEAD` và `git diff --numstat origin/dev...HEAD` trước khi đẩy nhánh.

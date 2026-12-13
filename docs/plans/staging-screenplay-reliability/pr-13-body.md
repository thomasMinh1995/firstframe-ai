Closes #357

## Đặt lời đề nghị và xác nhận trước việc cùng làm

- `fix/time-replies-before-shared-actions` → dev ở SHA `462e7042f19384aaecf2c348b7567b9aa90b485f`, dự toán 445 dòng. Thực tế 199 dòng.
- Kiểm một lượt đề nghị và xác nhận trước hành động phối hợp. Khi người nghe bảo người kia cứ làm, đối chiếu cách xưng hô, động từ và chủ thể ở hành động tiếp theo. Câu mệnh lệnh ngắn thiếu “cứ” phải có cái gật đầu của đúng người. Giữ thứ tự lời nói, cử chỉ và điểm dừng đã duyệt.
- Lời mời ngồi, đề nghị cầm lấy phải hướng đến đúng người sắp hành động. Không dùng việc đã làm ở phần mô tả vật để cho phép một lời hứa muộn. Giữ hai việc đang làm cùng lúc. Không thêm thoại khi không đủ căn cứ.
- RED trên dev với `cd backend && python -m pytest -p no:cacheprovider -q -rs tests/test_timed_replies.py` có 35 trượt, 29 đạt. Đã tái hiện bỏ qua xác nhận trước khi nhấc và cho qua lời mời ngồi sau khi đã ngồi. GREEN 64/64. Nhóm liên quan 948/948.
- Phát lại cùng sáu bộ đầu ra c10ace5 trên máy QA. Ở ca 4, lần sinh đầu đã tới bước cần kiểm lại bằng mô hình. Phát lại Writer ca 2 và 3 bỏ hai lượt nói lệch hành động, giữ hai câu hợp lệ của ca 3 và câu kết ca 2. Hai ca kiểm riêng vẫn bị chặn. Giữ nguyên ngân sách, kích thước yêu cầu Writer lớn nhất 8.974 trên 12.000 byte trong 17 mẫu cũ. Chưa dùng để tính điểm của lượt sinh mới.
- Trong checkout sạch ở thư mục tạm, xác minh không có dotenv hoặc DB thật, đặt `PYTHON_DOTENV_DISABLED=1`. Dùng SQLite và fixture QA riêng. `python -m pytest -p no:cacheprovider -q -rs` đạt 2162, bỏ qua 1 hợp đồng cũ chỉ chạy ở e5198db, 7 cảnh báo.
- Frontend dùng `npm ci --prefer-offline --no-audit --no-fund`, sau đó `pnpm typecheck && pnpm lint && pnpm test && pnpm build && git diff --check` đạt 37 suite. Kiểm trình duyệt 320 và 390 px đạt 48/48. Bỏ hai thay đổi tự sinh của Next. Kiểm `git diff --check origin/dev...HEAD` và `git diff --numstat origin/dev...HEAD` trước khi đẩy nhánh.

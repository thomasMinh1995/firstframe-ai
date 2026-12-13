Closes #357

## Phát triển cảnh theo thời lượng với nhân vật và vật dụng đã có

- `fix/develop-timed-outlines-with-existing-cast-and-props` → dev ở SHA `d53c08b132ce6cc15705bcaf30d8dec2d77512a5`, dự toán 482 dòng. Thực tế 299 dòng.
- Tạo dàn cảnh theo thời lượng khi đã có trong brief. Giữ số cảnh do tác giả chọn, không yêu cầu viết vắn tắt với phim có thời lượng, giữ lối cũ khi chưa có thời lượng. Dùng diễn tiến, phản ứng, thời điểm thử và hệ quả để chuẩn bị cho điểm dừng.
- Truyền tên nguyên văn khi sinh, khi tự sửa và khi viết. Bỏ phản ứng tùy chọn nêu đạo cụ chưa có hoặc câu bỏ lửng. Giữ cử chỉ có cơ sở ngay bên cạnh. Kiểm khi chuyển từ một vật nguồn sang nhiều vật đích cùng loại vượt số có sẵn ghi rõ theo cảnh. Chỉ yêu cầu làm lại cảnh lỗi, kiểm tiếp cả bản trước Writer.
- RED trên dev với `cd backend && python -m pytest -p no:cacheprovider -q -rs tests/test_timed_outline_continuity.py` có 54 trượt, 50 đạt. Thấy yêu cầu rút ngắn phim có thời lượng, tên tự bổ sung, phản ứng không có căn cứ và vượt số vật nhưng vẫn sang Writer. GREEN cùng lệnh 104/104. Nhóm liên quan 1.127/1.127.
- Giữ đầu ra c10ace5 và phát lại ngoại tuyến. Ca 3 cần sinh lại ở cảnh 2 câu 3. Ca 2 chỉ bỏ hai phản ứng thừa, các khối mở đầu của phim 1 và 3 không đổi. Hai ca hồi quy chưa qua. Trên 17 yêu cầu Writer cũ, lớn nhất 9.157 trên 12.000 byte. Cần sinh mới sáu ca trên staging và chấm theo v1 ở #385, chưa coi ngân sách giây là thời lượng đạt.
- Trong checkout sạch ở thư mục tạm, xác minh không có dotenv hoặc DB thật, đặt `PYTHON_DOTENV_DISABLED=1`. Dùng SQLite và fixture QA riêng. `python -m pytest -p no:cacheprovider -q -rs` đạt 2266, bỏ qua 1 hợp đồng cũ chỉ chạy ở e5198db, 7 cảnh báo.
- Frontend dùng `npm ci --prefer-offline --no-audit --no-fund`, sau đó `pnpm typecheck && pnpm lint && pnpm test && pnpm build && git diff --check` đạt 37 suite. Kiểm trình duyệt 320 và 390 px đạt 48/48. Bỏ hai thay đổi tự sinh của Next. Kiểm `git diff --check origin/dev...HEAD` và `git diff --numstat origin/dev...HEAD` trước khi đẩy nhánh.

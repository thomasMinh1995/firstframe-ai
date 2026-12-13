Closes #357

## Dùng thời lượng để phát triển tương tác hai chiều trước điểm dừng

- `fix/develop-two-way-reactions-within-scene-time` → dev ở SHA `5dad57b55990fccdeda4cc27ba6f55c0f3a7b3bf`, dự toán 459 dòng. Thực tế 407 dòng.
- Chuyển thời lượng của brief sang gợi ý chia thời gian cho phần mở cảnh, phản ứng làm thay đổi cách xử lý và điểm cắt. Dùng cả khi sửa riêng một cảnh. Giữ hành động duyệt sẵn, mời người đã có mặt phản ứng với việc người kia vừa làm. Không lấy số giây dự trù hoặc số câu làm kết quả đo.
- Loại cử chỉ dang dở, lặp bằng từ đệm và lời tùy chọn kể lại động tác. Giữ câu mời đúng lúc, câu hỏi, đối đáp, im lặng và giới hạn nhân vật. Không chèn phần diễn sau điểm dừng, không lấy lời kết làm gợi ý diễn xuất. Không đưa nội dung QA vào mã.
- RED tại SHA nền với `cd backend && python -m pytest -p no:cacheprovider -q -rs tests/test_two_way_scene_development.py` có 49 lỗi và 40 đạt. Thiếu phân bổ thời gian và người phản ứng, hiểu sai “chỉ có hành động” thành tên người, nhận lời thoại lặp. GREEN cùng lệnh đạt 89/89. Nhóm liên quan đạt 789/789.
- Đo 17 yêu cầu Writer đã lưu, lớn nhất 8.974/12.000 byte. Đối chiếu ngoại tuyến vẫn yêu cầu đúng thứ tự trước khi viết, cho phép đối đáp đúng chỗ. Còn chờ lượt mới trên staging trong #385 để chấm mạch, phút diễn và đối chiếu Langfuse. Chỉ dùng Gemini không gắn billing.
- Trong checkout sạch ở thư mục tạm, xác minh không có dotenv hoặc DB thật, đặt `PYTHON_DOTENV_DISABLED=1`. Dùng SQLite và fixture QA riêng. `python -m pytest -p no:cacheprovider -q -rs` đạt 2003, bỏ qua 1 hợp đồng cũ chỉ chạy ở e5198db, 7 cảnh báo.
- Frontend dùng `npm ci --prefer-offline --no-audit --no-fund`, sau đó `pnpm typecheck && pnpm lint && pnpm test && pnpm build && git diff --check` đạt 37 suite. Kiểm trình duyệt 320 và 390 px đạt 48/48. Bỏ hai thay đổi tự sinh của Next. Kiểm `git diff --check origin/dev...HEAD` và `git diff --numstat origin/dev...HEAD` trước khi đẩy nhánh.

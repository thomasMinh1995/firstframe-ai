Closes #357

## Phát triển diễn tiến và nhịp kết trước điểm dừng đã duyệt

- `fix/develop-scene-arcs-before-locked-cuts` → dev ở SHA `bc722c4a79d549cf31afe21911160d069c241775`, dự toán 480 dòng. Thực tế 424 dòng.
- Phần đầu #357 trên `bc722c4`. Chia thời lượng đã chọn cho các nhịp, ưu tiên diễn tiến trước mốc kết. Cho phép ánh nhìn, động tác tay hoặc phản ứng của người đã có mặt trước từng hành động, giữ khối gốc và câu kết. Kiểm lại điểm cắt của bản đã ghép bằng cùng bộ kiểm ở dàn cảnh. Nhận diện cùng một lần buông tay khi tóm tắt và brief diễn đạt khác nhau. Tách lời đã có người nói khỏi dòng hành động. Giữ đường đọc dữ liệu cũ.
- `python -m pytest -q tests/test_scene_development.py` trên dev có 52 lỗi do thiếu phần phát triển trước mốc, dùng đường viết tự do cho cảnh kết có mốc tay hoặc thiếu xử lý vai. Cùng 52 ca đã đạt, gồm hai nguồn dàn cảnh, các độ dài từ 120 đến 180 giây, bảo toàn hành động, người chưa bước vào cảnh, chi tiết lặp, câu kết và giữ im lặng. Không tự thêm lượt gọi hay nâng hạn mức.
- Kiểm khâu dựng 17 yêu cầu bằng dữ liệu trước sửa, không gửi ra mạng. Có cả dàn cảnh từng trượt để thử giới hạn. Yêu cầu lớn nhất 7.497/12.000 byte. Ba cảnh của A đều dưới 3.700 byte. Kết quả này chỉ kiểm cách đóng gói. Chưa phải lần đo sáu ca.
- Tiêu chí về chuyển biến quan hệ và thời lượng phải đọc theo metric v1 sau phần đặt thoại. Bộ lọc dựa trên dấu hiệu tiếng Việt có thể loại chi tiết phù hợp hoặc bỏ sót cách diễn đạt khác. Đã tách phần đặt thoại trong kế hoạch để kiểm và triển khai độc lập.
- Trong checkout sạch ở thư mục tạm, xác minh không có dotenv hoặc DB thật, đặt `PYTHON_DOTENV_DISABLED=1`. Dùng SQLite và fixture QA riêng. `python -m pytest -p no:cacheprovider -q -rs` đạt 1476, bỏ qua 1 hợp đồng cũ chỉ chạy ở e5198db, 7 cảnh báo.
- Frontend dùng `npm ci --prefer-offline --no-audit --no-fund`, sau đó `pnpm typecheck && pnpm lint && pnpm test && pnpm build && git diff --check` đạt 37 suite. Kiểm trình duyệt 320 và 390 px đạt 48/48. Bỏ hai thay đổi tự sinh của Next. Kiểm `git diff --check origin/dev...HEAD` và `git diff --numstat origin/dev...HEAD` trước khi đẩy nhánh.

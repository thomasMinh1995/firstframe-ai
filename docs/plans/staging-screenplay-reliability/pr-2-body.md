Closes #353

## Kiểm đúng cảnh, chủ thể, hướng, thứ tự và điểm cắt trước Writer

- `fix/verify-scene-actions-before-preserving-cuts` → dev ở SHA `dbe03c0d1ffc8080241d457150d7e01b647858c1`, dự toán 466 dòng. Thực tế 444 dòng.
- Nối tiếp #386 và giữ #385 riêng để báo nghiệm thu. Tách hành động đã diễn ra khỏi dự định hoặc lời thoại. Kiểm chủ thể, số lần thử, hướng và thứ tự vận động, lời đề nghị trước sự đồng ý, mốc buông tay ở cuối. Chỉ đồng nhất đại từ với tên khi có một diễn viên và cùng hành động. Kiểm riêng trước khi giữ cảnh và kiểm bản ghép trước Writer.
- Giữ tình huống mở khi tác giả chỉ rõ đoạn chuyển cảnh và giữ cả mốc hành động lẫn mốc dừng tay trong Story Plan. Giới hạn ở các cấu trúc tiếng Việt có căn cứ trong brief. Người đọc vẫn cần xác minh ngữ nghĩa, nhịp phim, các biến thể khác và kết quả thật.
- `python -m pytest -q tests/test_staging_scene_evidence.py` trên dev trượt 29 và đạt 17, gồm cảnh sai hướng vẫn được bảo toàn và bỏ sót lần kéo thừa. Cùng kỳ vọng sau sửa đạt 46/46. Không dùng tên nhân vật hoặc đáp án QA trong quy tắc.
- Phát lại ngoại tuyến các dàn cảnh đã lưu cho thấy chặn đúng hành động thừa và sai hướng, sửa trùng thao tác, nhận hành động sau khi đồng ý và vẫn phát hiện cảnh thiếu yêu cầu. Đây là hồi quy có sử dụng A/B. Nghiệm thu trên staging sẽ sinh mới sau #356 và #357.
- Trong checkout sạch ở thư mục tạm, xác minh không có dotenv hoặc DB thật, đặt `PYTHON_DOTENV_DISABLED=1`. Dùng SQLite và fixture QA riêng. `python -m pytest -p no:cacheprovider -q -rs` đạt 1374, bỏ qua 1 hợp đồng cũ chỉ chạy ở e5198db, 7 cảnh báo.
- Frontend dùng `npm ci --prefer-offline --no-audit --no-fund`, sau đó `pnpm typecheck && pnpm lint && pnpm test && pnpm build && git diff --check` đạt 37 suite. Kiểm trình duyệt 320 và 390 px đạt 48/48. Bỏ hai thay đổi tự sinh của Next. Kiểm `git diff --check origin/dev...HEAD` và `git diff --numstat origin/dev...HEAD` trước khi đẩy nhánh.

Closes #505

## Thay đổi

- Tự nhận diện Vải đầu mùa và đoạn kể tiếng Việt khi ít từ khớp từ điển. Giữ ưu tiên chọn tay và bước xác nhận khi khó phân biệt.
- Khi Làm rõ trả về 0 câu hỏi, hiện “Ý tưởng đã đủ rõ để tạo khung truyện.” Nút chỉ đưa tới phần tạo khung. Khi đã có bản, giữ đường đọc Story plan. Khi còn câu hỏi, giữ hướng dẫn trả lời hoặc để mở. Chỉ báo số câu mới khi người viết chủ động làm rõ thêm.
- Không đổi prompt, provider, định dạng dự án hay cấu hình staging.

## Kiểm chứng

- RED trên `25c1ecf`. `python -m pytest -q tests/test_language_detection.py` trượt 5 ca, có V1. `pnpm test` trượt vì thanh Bước tiếp theo vẫn nhắc xem lựa chọn trống.
- GREEN với cùng kỳ vọng. Qua 32 test nhận diện và 40 bộ frontend. Backend qua 4.170 test, bỏ qua 1 ca chỉ áp dụng cho phiên bản cũ. Trên 20 ý tưởng mẫu, tự nhận diện tiếng Việt tăng từ 10 lên 19. N6 có trích dẫn tiếng Anh nên cần chọn tay.
- Chrome với SQLite tạm, tắt dotenv, AI và Google giả lập, web 3155/3156 và API 8155. `node tests/clarification-language-recovery.browser.cjs`, `node tests/clarification-summary-focus.browser.cjs`, `node tests/authentication.browser.cjs` và `node tests/first-story-plan-adoption.browser.cjs` đều đạt. Ở 320, 390 và 1440 px, Tab/Enter đi từ chất liệu đến nút tạo khung với tiêu điểm rõ và chỉ gửi một lượt Làm rõ. Chọn làm rõ thêm mới gửi lượt thứ hai. `pnpm test:browser:screenplay-mobile` đạt 52/52.
- Qua `pnpm typecheck && pnpm lint && pnpm test && pnpm build && git diff --check` và `git diff --check origin/dev...HEAD`. `git diff --numstat origin/dev...HEAD` có 188 dòng thêm, 19 dòng xóa, tổng 207 trên 11 tệp.
- Ngoài CI, bài `author-led-workflow.browser.cjs` còn bộ chọn nút cũ. Kiểm lại bằng bản QA tạm khớp giao diện hiện tại đã qua đến PDF. Xem plan để biết chi tiết.

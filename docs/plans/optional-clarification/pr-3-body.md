Refs #959

## P0 · 03 · Làm rõ tùy chọn

Khi tác giả trở về Chất liệu, nút viết tiếp và hướng dẫn mở kịch bản, dàn cảnh hoặc Story plan theo thứ tự ưu tiên đó. Menu vẫn có sáu mục. Tác giả có thể xem lại câu hỏi khi nguồn còn khớp hoặc chủ động nhờ AI.

Tour giữ tiến độ cũ hợp lệ, cho phép đi tiếp từ khung tự viết và bỏ qua bước 3 nếu không có kết quả Làm rõ dùng được. Khi xem lại, nút Trước và Tiếp đi theo thứ tự của tour. Hướng dẫn tính lại vị trí các nút sau khi nhận đúng bước trên màn hình ngang.

## Cách kiểm tra

- Trong `frontend`, chạy `pnpm typecheck && pnpm lint && pnpm test && pnpm build`. Kiểm tra cả `git diff --check`.
- Trước sửa, `optional-clarification.cjs` trả về `idea` cho dự án có khung tự viết. Sau sửa, trả về `draft`. Kiểm tiến độ v2–v4, hai ngôn ngữ, nguồn thay đổi và lỗi lưu.
- Dùng Chrome với dữ liệu mẫu, chạy `node tests/contextual-guide.browser.cjs` và `node tests/onboarding-seven-steps.browser.cjs`. Tại 320, 390 và 1440 px, dùng bàn phím mở menu, tiếp tục khung và hoàn tất tour cũ. API chỉ nhận GET, bản thảo giữ nguyên.
- Dùng tài khoản Google mô phỏng với `node tests/authentication.browser.cjs`. Tại 568×320, nút sang Viết & sửa từng vượt đáy khoảng 10 px. Sau sửa, cả nút này và nút xem tour đều hiện trọn vẹn bằng VI và EN.

## Phạm vi và khôi phục

Nhánh `feat/optional-clarification` vào `dev` độc lập với #954 và #958. Nút tạo khung đầu thuộc #958. Trên bản ghép cục bộ với #958, đã thử tự viết câu đầu, lưu, tiếp tục bước 4 và sang bước 5 bằng API mô phỏng. Đã kiểm cả `node tests/first-story-plan-adoption.browser.cjs` với SQLite tạm và nhà cung cấp giả.

Giữ issue mở để nghiệm thu toàn hành trình P0. Nếu hướng dẫn làm thay đổi bản thảo hoặc tự gọi AI, hoàn tác PR và kiểm lại dự án cùng tiến độ tour đã lưu. Không đổi API hay dữ liệu lưu.

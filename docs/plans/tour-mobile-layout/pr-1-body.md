## Giữ tiêu đề nháp và nút hoàn tất tour trên điện thoại

Closes #614

- Ở Chất liệu 2/7, giữ tiêu đề lượt nháp dưới thanh tạm dừng khi xoay từ ngang sang dọc. Tôn trọng thao tác cuộn đọc hoặc chuyển tiêu điểm.
- Ở Lưu 7/7, giữ Trước, Hoàn tất hướng dẫn và Bỏ qua hướng dẫn trong tầm nhìn ngay tại 320 × 568. Đặt số bước cạnh tiêu đề. Vẫn có đủ chỉ dẫn, hai nút khám phá và vùng đánh dấu thanh lưu.
- Giữ nguyên nội dung, tiến độ, API và dữ liệu dự án. [Kế hoạch và số đo](https://github.com/thomasMinh1995/firstframe-ai/blob/fix/tour-mobile-layout/docs/plans/tour-mobile-layout/plan.md).

## Kiểm thử

- Trước sửa trên `1240d98`, tiêu đề bị che sau khi xoay về 320, 360 và 375 px. Ở 320 × 568, Bỏ qua hướng dẫn kết thúc ở 576 px, Finish tour ở 600 px trong khi thẻ chỉ đến 552 px.
- Sau sửa trên nền `93d7fc7`, tiêu đề và nút tiếp tục hiện đủ, tiếp tục về đúng 2/7. Hoàn tất nằm ở 459–503 px. Đã đo trước khi cuộn hoặc nhấn Tab bằng kiểm tra vị trí và phần tử nhận thao tác.
- Kiểm thêm chữ lớn trên bản đầu của PR. Ở 200%, Hoàn tất bắt đầu tại 617 px trong tiếng Việt và 668 px trong tiếng Anh. Sau khi cho cuộn phần đọc từ tiêu đề, cả ba nút hiện trong 30/30 ca trên macOS ở 320, 360, 390 px với cỡ chữ 100% đến 200%. Dùng End và Home để đọc hết nội dung ở cỡ 200%.
- Tái hiện lỗi của [CI trên Linux](https://github.com/thomasMinh1995/firstframe-ai/actions/runs/50338411984/job/155284215906) với DejaVu Sans và cỡ chữ 200%. Nút Bỏ qua lúc đầu ở 480–558 px. Sau sửa ở 461–539 px, bên trong mép thẻ 552 px. Kiểm lại bằng Chromium 156 trên Linux, tour đạt 55/55, Bot và chuyển ngôn ngữ đều đạt. Trên macOS, chờ sự kiện kết thúc cuộn trước khi bấm Home và lặp lại riêng ca này 12 lần.
- Từ frontend chạy `pnpm typecheck && pnpm lint && pnpm test && pnpm build && git diff --check` đạt, gồm 46 bộ kiểm thử.
- Chrome 159 và Playwright 1.65.1, `node tests/onboarding-seven-steps.browser.cjs` đạt 55/55, `node tests/contextual-guide.browser.cjs`, `node tests/ui-language.browser.cjs` cả bật và `--disabled`, `node tests/authentication.browser.cjs` đều đạt. Chạy `pnpm test:browser:screenplay-mobile` đạt 52/52.
- Thử thêm 16/16 ca chạm sau đăng nhập Google giả lập, Việt và Anh, ở 320, 360, 375, 390 px. Kiểm Tab, Shift+Tab, Enter và Escape trên điện thoại mô phỏng và desktop. Nút chính tương phản 9,84∶1, viền tiêu điểm tối thiểu 5,66∶1.
- Dùng worktree riêng, `PYTHON_DOTENV_DISABLED=1`, API mô phỏng và SQLite tạm. Không dùng tài khoản thật, dữ liệu staging hoặc production.
- Kiểm `git diff --check origin/dev...HEAD` và `git diff --numstat origin/dev...HEAD` trên 8 tệp, thêm 260 dòng, xóa 33 dòng, tổng 293/499.

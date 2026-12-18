## Mở lại lượt nháp từ hướng dẫn

Closes #599

- Giữ lời nhắc cùng nút Tiếp tục hướng dẫn khi mở lượt nháp ở bước Chất liệu của đúng dự án. Nút bị khóa lúc tải. Khi mở xong, chọn Tiếp tục hướng dẫn để quay về bước 2/7.
- Đo chiều cao thanh lưu và lời nhắc sau khi chuyển công đoạn. Đưa tiêu điểm tới bảng nháp, tránh che tiêu đề Create draft khi thanh lưu xuống dòng.
- Hiện “Đang mở lượt nháp đã lưu…” hoặc “Opening saved draft run…” cho lượt có sẵn. Tách GET khỏi nhánh khởi tạo. Dừng nếu dự án thay đổi trong lúc lưu.

## Kiểm thử hồi quy

- Bản gốc `180612a` trên Chrome 159. Lệnh `node tests/onboarding-seven-steps.browser.cjs` có 41 ca con cũ đạt và 6 ca mới lỗi. Nút tiếp tục ở y=−238…−194 trên 320 × 568. Trạng thái tải ghi nhầm đang tạo nháp. `node tests/ui-language.browser.cjs` bắt được tiêu đề bị che ở y=107–129.
- Sau sửa, chạy lại cùng lệnh với giao diện Việt và Anh. Tour đạt 48/48. Ở 320 × 568, nút nằm tại y=162–206 và tiêu đề tiếng Anh tại y=262–284. Đủ 15/15 điểm trên mỗi vùng trước thao tác cuộn của người dùng.
- Kiểm bàn phím bằng Tab, Shift+Tab, Enter, Space và Escape trên Vải đầu mùa với 320 × 568, 390 × 844, 1470 × 780, 568 × 320 và 320 × 260. Tiêu điểm tới bảng nháp và quay lại đúng Chất liệu khi tiếp tục. Kiểm lỗi tải rồi thử lại, tải lại trang, đổi dự án và bỏ qua. Ứng dụng chỉ gửi GET khi xem lượt có sẵn. Khi tạo mới, API giả lập nhận đúng một POST.
- Worktree riêng, tắt dotenv, `npm ci --offline`, `pnpm typecheck && pnpm lint && pnpm test && pnpm build && git diff --check` qua với 44 bộ unit. Chạy `node tests/contextual-guide.browser.cjs` và hai cấu hình của `ui-language.browser.cjs`, gồm `--disabled`.
- `pnpm test:browser:screenplay-mobile` đạt 52/52 với SQLite tạm và provider giả. Kiểm thêm trình đọc nháp, ngữ cảnh dự án trên mobile và đăng nhập Google giả lập. Tour sau đăng nhập đạt 48/48. Cả bốn ca chạm ở 320 và 390 px đều quay lại được bước 2 dù nút của lượt nháp bị khóa. Không dùng dữ liệu staging.
- Khi review #602, cả CI của `dev` và PR cùng báo hết thời gian chờ Dàn cảnh. Đã đợi tiêu điểm về nút Sửa sau Escape trước khi thao tác tiếp. Ca mô phỏng trên Chrome chuyển từ lỗi sang đạt ở 320 và 390 px. Bộ song ngữ đạt ở cả ba kích thước, gồm 1440 px.

## Phạm vi

`fix/guide-draft-resume` → `dev` tại `fa60c67` sau khi đồng bộ lại. `git diff --check origin/dev...HEAD` và `git diff --numstat origin/dev...HEAD` cho **9 tệp, +207/−31 dòng, tổng 238**. Không thêm phụ thuộc hoặc thay API.

[Chi tiết kiểm thử](https://github.com/thomasMinh1995/firstframe-ai/blob/fix/guide-draft-resume/docs/plans/guide-draft-resume/plan.md)

Closes #562

## Đã sửa

- Thu gọn bộ chọn dự án khi rời bước 1. Khi thực hành, tính vị trí cuộn theo chiều cao thực của các thanh đang ghim.
- Giữ một lời nhắc cùng nút tiếp tục trong tầm nhìn. Màn hình thấp chỉ ghim lời nhắc. Giữ nguyên điều kiện qua bước, kể cả khi chờ, gặp lỗi và tải lại.
- Bot và bước 2 đợi danh sách lượt nháp của đúng dự án. Khi tải lỗi, cho thử lại bằng GET. Bỏ qua kết quả muộn của dự án đã rời. Giữ nhãn Việt và Anh.

## Kiểm chứng

- Chrome, build production, cùng `node tests/onboarding-seven-steps.browser.cjs`. Trên `3eb2c1d`, 27 ca con bắt được nút bị che, lời nhắc ngoài màn hình hoặc gợi ý làm rõ khi chưa có dữ liệu. Sau sửa qua 42/42 kiểm tra, kể cả bài tổng, ở cả hai cấu hình ngôn ngữ.
- Đo 15 điểm mỗi vùng trước khi cuộn tay. Nút cao 46 px ở 320 × 568 chuyển từ bị che hoàn toàn sang hiển thị trọn vẹn. Kiểm thêm 360 × 600, 320 × 640, 375 × 667, 390 × 844, 1470 × 780, 320 × 260 và 568 × 320.
- Đã kiểm tra Tab, Shift+Tab, Enter, Space và Escape ở 320, 390 và 1470 px. Tương phản chữ thấp nhất đã đo 4,90:1, viền tiêu điểm 5,66:1. Khi chỉ xem hướng dẫn, các ca hồi quy không ghi dự án hoặc gọi AI.
- `pnpm typecheck && pnpm lint && pnpm test && pnpm build && git diff --check` qua 43 bộ test trên nền `5ad7f20` của #578. Qua các bộ Bot, đổi ngôn ngữ, thư viện và đọc góp ý. `pnpm test:browser:screenplay-mobile` qua 52/52 với SQLite tạm và provider giả. Đăng nhập Google mô phỏng và 42/42 kiểm tra tour trong phiên giả lập đều thành công.
- `git diff --check origin/dev...HEAD` và `git diff --numstat origin/dev...HEAD` cho 14 tệp, +302/−31 dòng, tổng 333/499.

Xem [kế hoạch và số đo](https://github.com/thomasMinh1995/firstframe-ai/blob/fix/guide-practice/docs/plans/guide-practice/plan.md). Bản sửa chưa triển khai lên staging.

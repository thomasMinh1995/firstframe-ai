## Thay đổi

- Đồng bộ tên hành động trong bước Làm rõ với nút thật của từng dự án. Nêu rõ có thể để trống câu hỏi để AI đề xuất.
- Mở rộng suite tour trong CI để đi từ dự án mới tới Story plan, kiểm tra focus và xác nhận chỉ bấm nút thật mới gửi yêu cầu tạo kế hoạch.
- Cập nhật README cùng lệnh chạy lại tour 7 bước. Suite legacy vẫn chứa ca cho luồng Làm rõ cũ như được ghi trong bằng chứng R2b.

## Kiểm thử

- **RED trên `c69a24a`** `onboarding-seven-steps.browser.cjs` thất bại vì tour hiển thị **Tạo khung truyện** cho dự án đã có Story plan. Test yêu cầu **Tạo đề xuất khung truyện**.
- **GREEN** Chạy lại cùng suite production trên Chrome ở 1280 px và 390 px. Các suite `saved-library.browser.cjs` và `feedback-target-reading.browser.cjs` cũng qua.
- **Cổng frontend** `pnpm typecheck && pnpm lint && pnpm test && pnpm build && git diff --check` qua. Có 31 bộ test frontend.
- **Môi trường** Checkout tạm trên macOS, không có file môi trường tự nạp. Playwright 1.65.1 dùng dữ liệu giả lập cho API dự án.
- **Số dòng thêm + xóa** 197.

Closes #111

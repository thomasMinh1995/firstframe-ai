# Đồng bộ tour 7 bước với màn Làm rõ

- Task loại `fix` theo issue [#111](https://github.com/thomasMinh1995/firstframe-ai/issues/111).
- Nhánh `fix/onboarding-tour-regression` xuất phát từ `dev` tại `c69a24ac1e8527ae9492e19d16a77306d94c744c`.
- PR 1 dự kiến dưới 250 dòng thêm + xóa, gồm mã, kiểm thử và tài liệu.

## Mục tiêu và nghiệm thu

1. Tour hướng dẫn người dùng bỏ trống câu hỏi để AI đề xuất và gọi đúng tên nút tạo khung truyện cho dự án mới hoặc dự án đã có Story plan.
2. Suite Chrome 7 bước trong CI kiểm tra thêm một dự án mới. Sau khi làm rõ, người dùng có thể để mở một câu hỏi và chủ động tạo Story plan. Tour trả focus vào câu hỏi chưa trả lời. Việc điều hướng tour không tạo khung truyện, gọi AI hoặc ghi dự án.
3. README và hướng dẫn chạy lại mô tả đúng tour 7 bước cùng suite đang chạy trong CI. Giữ bằng chứng nghiệm thu cũ và các ca kiểm của suite legacy để tiếp tục truy vết.

## Cách kiểm

- Thêm các ca vào `onboarding-seven-steps.browser.cjs`, chạy trên production build của baseline. RED tại bước Làm rõ. Test tìm **Tạo đề xuất khung truyện** với dự án đã có Story plan, nhưng tour chỉ hiện **Tạo khung truyện**.
- Cập nhật lời hướng dẫn và tài liệu. Chạy lại cùng suite với Chrome ở 1280 px và 390 px để xác nhận GREEN.
- Chạy `pnpm typecheck && pnpm lint && pnpm test && pnpm build && git diff --check`.
- Checkout sạch, không có file môi trường do runtime tự nạp. Kiểm thử onboarding chặn API dự án với dữ liệu giả, không cần backend hay DB.

## Kết quả

- Cùng suite Chrome qua ở 1280 px và 390 px sau bản sửa.
- Typecheck, lint, 31 bộ test frontend, build production và `git diff --check` đều qua.
- Các suite Chrome Bản đã lưu và Đọc góp ý cũng qua với fixture dùng chung.

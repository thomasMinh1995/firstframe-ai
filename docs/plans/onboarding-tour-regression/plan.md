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

## Đồng bộ sau thay đổi quy trình nhận Story plan

- RED tại `dev` `7fd02fee3f088a4b32df43636d66f4eea7eb692b`. Tiếp tục PR #243 trên nhánh cũ, đồng bộ với `2b6a222` trước lần kiểm cuối. Dự toán dưới 360 dòng thêm và xóa cho toàn PR.
- Dùng chung nhãn nút trong Làm rõ. Sau khi AI lưu đề xuất đầu tiên, tour dẫn đến bước Story plan để đọc và tự chọn **Dùng khung này**. Chỉ tiếp tục qua Dàn cảnh sau khi tác giả chọn dùng. Việc mở, đọc và điều hướng tour không trực tiếp ghi dự án hay gọi AI.
- RED trên dev bằng ca đi từ dự án mới qua Làm rõ với một câu còn mở, nhận một đề xuất chưa áp dụng và tiếp tục tour. GREEN với cùng kỳ vọng ở 320×900, 390×900 và 1440×900. Giữ các kiểm tra tour đã có. Kiểm thêm fixture thật và bộ mobile.
- Trên dev, lời hướng dẫn chưa ghi cách bỏ trống câu hỏi. Khi kiểm riêng kết quả API hợp lệ, nút **Tiếp tục hướng dẫn** vẫn bị khóa vì chưa có bản đang viết.
- Qua tour bảy bước với API mô phỏng ở 320, 390, 1280 và 1440 px. Qua cùng hành trình khi dùng API fixture SQLite ở 320, 390 và 1440 px, kể cả khi đề xuất có bản đọc sớm. Sau khi bấm **Thực hành**, tiêu điểm ở Story plan và tác giả tự bấm **Dùng khung này** trước khi tiếp tục sang Dàn cảnh.
- Qua test nhận Story plan đầu tiên, typecheck, lint, 34 bộ test frontend, production build và kiểm diff.
- Bộ browser mobile với fixture SQLite qua 46/46 ca ở 320 px và 390 px.

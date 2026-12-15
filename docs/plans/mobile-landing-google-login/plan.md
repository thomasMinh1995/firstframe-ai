# Landing mobile và đăng nhập Google

[Issue #410](https://github.com/thomasMinh1995/firstframe-ai/issues/410) · Fix · `fix/mobile-landing-google-login` → `dev`

Baseline `7b1e6f72f321e9f93b70603dd10c83ddf0604928`. Một PR, dự toán 300 dòng thêm + xóa, tối đa 499 dòng. Các phần dùng chung suite browser xác thực. Sửa đăng nhập Google trước, tiếp theo là landing.

## Phạm vi và nghiệm thu

1. **Google tại `/workspace`.** Ở 320 và 390 px, card có lề, tiêu đề nhỏ hơn và có khoảng cách với mô tả, nút. Mô tả vì sao cần đăng nhập. Liên kết quay về `/` hoạt động. Thấy trạng thái chờ khi luồng Google đang chạy. Đóng popup cho phép thử lại với thông báo hủy riêng. Lỗi đăng nhập có thông báo phù hợp.
2. **Landing tại `/`.** Tiêu đề giữ hai cụm “khoảnh khắc” và “phim ngắn” trên cùng dòng trong từng cụm ở cỡ chữ mặc định. Hai CTA có vùng bấm cao từ 44 px và viền focus. CTA xuống hàng lúc tăng cỡ chữ mà trang vẫn vừa bề rộng. Trích đoạn ở 320 px có thêm chỗ cho nội dung và giữ chữ monospace, dấu tiếng Việt và các khối kịch bản.

## Kiểm thử

- Checkout riêng từ `origin/dev`. Kiểm theo tên file dotenv và truyền rõ biến QA. Build Google dùng biến công khai giả lập. Playwright thay SDK Google và mọi API của ca kiểm bằng fixture, nên các ca này chạy độc lập với dữ liệu dự án và SQLite.
- **RED/GREEN:** `AUTH_TEST_URL=http://127.0.0.1:3046 node tests/authentication.browser.cjs` với Playwright theo phiên bản CI. Trên baseline dự kiến thiếu bố cục card và trạng thái mở/hủy riêng. Tiêu đề ngắt ngang hai cụm và trích đoạn 320 px có vùng chữ hẹp. Sau khi sửa, chạy lại các kỳ vọng đó ở cả hai viewport và giữ các ca auth cũ.
- Chạy `pnpm typecheck && pnpm lint && pnpm test && pnpm build && git diff --check`. Xem ảnh Chrome ở 320/390 px, kiểm diff toàn PR và theo dõi mọi check GitHub trên head.

## Trạng thái

RED trên baseline ở cả 320 và 390 px. SDK giả lập chạy đủ ba nhánh, nhưng nút Google thiếu trạng thái chờ, hủy và chặn popup cùng báo lỗi chung. Chrome đo mỗi cụm tiêu đề landing trải trên hai dòng.

GREEN trên cùng ca kiểm Chrome. Ở 320 và 390 px, đăng nhập có lề và trạng thái chờ, hủy, chặn popup và lỗi xác thực. Thử lại và quay về landing đều hoạt động. Hai CTA landing có focus và xuống hàng ở cỡ chữ 200% mà không tràn ngang. Ảnh Chrome ở hai độ rộng xác nhận ngắt dòng và trích đoạn đọc rõ.

Cổng frontend đầy đủ qua 37 suite. Ca Google dùng SDK và tài khoản giả lập, với lỗi popup theo [tài liệu Firebase](https://firebase.google.com/docs/reference/js/v8/firebase.auth.Auth#signinwithpopup).

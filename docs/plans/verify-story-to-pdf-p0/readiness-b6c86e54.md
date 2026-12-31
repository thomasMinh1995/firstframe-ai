# Chuẩn bị nghiệm thu #353 sau #891 · 29/12/2026

**Đã xác minh triển khai, chưa chạy lại [#353](https://github.com/thomasMinh1995/firstframe-ai/issues/353).** Chưa có mẫu Gemini mới để xác nhận phục hồi. Giờ Việt Nam.

## Bản triển khai

- [PR #891](https://github.com/thomasMinh1995/firstframe-ai/pull/891) đã squash lúc 17:20:56 từ `96469ae4` vào [`b6c86e54`](https://github.com/thomasMinh1995/firstframe-ai/commit/b6c86e54d10495dbadbfe61318755785efe1a369). Cùng cây Git `ebceb7d6`, cha duy nhất `3570930c`. Dev đã fast-forward từ `3570930c` lên `b6c86e54`. Main giữ `180612ad`. Cả hai khớp origin.
- [Checks](https://github.com/thomasMinh1995/firstframe-ai/actions/runs/52499896523), [mobile](https://github.com/thomasMinh1995/firstframe-ai/actions/runs/52499896390) và [deploy](https://github.com/thomasMinh1995/firstframe-ai/actions/runs/52499896507/job/162419623361) thành công đúng SHA. Lúc 17:33:43 trình cài đặt kiểm tra release, báo `install_rc=0`, `rollback=none`, `probe=200/200/401` cho health, trang chủ và truy vấn danh tính chưa đăng nhập. Job kết thúc 17:35:08. Xác minh qua log triển khai tự động, chưa mở phiên QA trên máy chủ.
- Checkout sạch ở SHA squash đạt 437/437 kiểm thử backend liên quan, 6/6 nhóm kiểm retry và 6/6 brief ngoại tuyến với 16 prompt không đổi. Xác minh đúng 6 hồ sơ nguồn cũ, chặn 55 biến thể sai. SQLite tạm, chặn mạng, không gọi model.

## Gemini và quyết định

- Cloud Monitoring dự án dùng chung từ 15:00 tới 17:35:32 ghi 53 lượt GenerateContent, gồm 49 HTTP 200, 4 HTTP 503, 0 HTTP 429. Các điểm đo không đổi so với 17:07:43 và 17:21:31. Log hai lô cũ có 4 lỗi, ở bước góp ý kịch bản, đánh giá kế hoạch, lập kế hoạch và tạo dàn cảnh. Khoảng đo phản hồi 200 cuối kết thúc lúc 16:08:19, khoảng 503 cuối lúc 16:08:31. Chưa có bằng chứng dịch vụ đã ổn định trở lại.
- Billing được xác nhận tắt. Gemini 3.5 Flash Lite còn 447/500 lượt miễn phí tại thời điểm đọc. Không giữ chỗ quota. Không gửi lệnh thăm dò.
- Giữ #353 mở. Kiểm lại dữ liệu phát sinh tự nhiên, báo người giao việc trước khi nghiệm thu. Khi được giao chạy, đối chiếu lại SHA, cấu hình, trace, quota và billing. Sáu ca mới, tối đa 16 lượt/ca và 96 lượt cả lô tính cả lỗi, giữ quy tắc dừng đã thống nhất. Không nối lô cũ. Dùng [tiêu chí đã chốt](readiness-3570930c.md).

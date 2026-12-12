# QA-02 — Đăng nhập Google thật trên staging

## Chuẩn bị ngày 12/12/2026

**Đang chờ deploy qua HTTPS.** Phiên bản cần triển khai từ `dev` là
[`58ac8c9`](https://github.com/thomasMinh1995/firstframe-ai/commit/58ac8c977a3af6c0d07ce8f53141b66726061109).
[Checks](https://github.com/thomasMinh1995/firstframe-ai/actions/runs/48932041130)
và [kiểm thử mobile](https://github.com/thomasMinh1995/firstframe-ai/actions/runs/48932041149)
đã đạt. Trong [workflow Staging](https://github.com/thomasMinh1995/firstframe-ai/actions/runs/48932041082),
job `compose` đạt và job `deploy` được bỏ qua.

- GitHub Environment `staging` chỉ cho phép nhánh `dev`. Đã kiểm ba biến
  Compute Engine và đối chiếu bốn biến Firebase Web với cùng ứng dụng.
- Google provider đã bật. Cần thêm hostname HTTPS vào Authorized domains.
- VM chạy với Persistent Disk riêng. Serial log xác nhận ext4 được mount
  tại `/srv/firstframe-staging/data`, thư mục `backend` có UID/GID
  `10001:10001` và mode `750`. Cần kiểm file SQLite sau khi chạy ứng dụng.

## Nghiệm thu cùng một bản triển khai và một tài khoản thử thường

| Bước kiểm trên staging | Kết quả |
| --- | --- |
| URL HTTPS, SHA frontend và API, ADC và SQLite trên đĩa riêng | Chờ deploy |
| `/health` trả 200 và `/api/auth/me` trả 401 khi chưa đăng nhập | Chưa chạy |
| Popup Google thật và request từ giao diện trả 200 đúng tài khoản | Chưa chạy |
| Lưu rồi mở lại dự án hư cấu | Chưa chạy |
| Đăng xuất rồi tải lại trang về màn đăng nhập | Chưa chạy |

## Diễn tập trước đó

Lượt kiểm cục bộ ngày 29/11 dùng SQLite tạm. Backend có 960 test đạt,
1 skip. Frontend qua typecheck, lint, 30 bộ test và build.
Xem [báo cáo kỹ thuật qua PR #151](qa02-technical-rehearsal-2026-11-29.md).

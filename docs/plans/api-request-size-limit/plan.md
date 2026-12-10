# SEC-06 · Giới hạn kích thước request API

- Issue [#271](https://github.com/thomasMinh1995/firstframe-ai/issues/271).
- Nhánh `fix/api-request-size-limit`, base `dev`, SHA `7746763bd5a0d56b8cf24e632f46a0acad0ed703`.
- Dự toán 150–260 dòng thêm và xóa. PR độc lập.

## Nghiệm thu

- Giới hạn request API thông thường 8 MiB mặc định. Cho phép đặt `API_MAX_REQUEST_BYTES` khi có kịch bản lớn hơn. Trả 413 trước khi đọc body nếu độ dài khai báo quá ngưỡng hoặc ngay khi nhận đủ byte vượt ngưỡng.
- Gói dataset vẫn dùng ngưỡng 25 MiB. Import có thêm 512 KiB cho lựa chọn giải quyết xung đột. Xác thực và kiểm tra quyền vẫn chạy trước khi xử lý request.

## Kiểm chứng

- RED trên baseline bằng `tests/test_request_body_limit.py::test_oversized_generation_stops_before_provider_or_full_body`. JSON hợp lệ được chấp nhận cả khi có và khi thiếu độ dài khai báo, trong khi kỳ vọng là 413.
- Chạy lại cùng ca GREEN. Kiểm JSON trong ngưỡng, bundle thật được tạo từ dữ liệu giả, và toàn bộ backend trên SQLite tạm với dotenv tắt.
- Từ frontend chạy `pnpm typecheck && pnpm lint && pnpm test && pnpm build && git diff --check`. Tự review diff và theo dõi bốn check trên đúng head.

RED: cả hai request quá ngưỡng trả 200 trên baseline. GREEN: trả 413 sau 0 lần đọc với độ dài khai báo và sau 2 phần khi nhận dần. Nhóm 36 ca backend liên quan và toàn bộ 965 test backend (1 skipped) đạt. Chuỗi frontend xanh với 31 suite.

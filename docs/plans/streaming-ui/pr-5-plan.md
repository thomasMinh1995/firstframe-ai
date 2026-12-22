# Streaming UI 05 · NDJSON v2 cho Trợ lý

Tính năng `feat/assistant-stream-v2` → `dev` tại `cca162f1aa9076141d5874810c982bf1304f4df9`. Sau #696 và #698. [Issue #701](https://github.com/thomasMinh1995/firstframe-ai/issues/701) · [Tiêu chí nghiệm thu](pr-5-body.md). Dự toán 450 dòng, tối đa 499.

Giữ v1 mặc định. Khi client yêu cầu v2 ở Góp ý hoặc Viết và sửa, kiểm chủ, ID và nguồn, đăng ký lượt trong SQLite trước khi gọi AI. Phát meta trước tiến độ và đúng một kết thúc. Ngắt kết nối vẫn giữ kết quả trên nguồn đã gửi. Chỉ gộp tiến độ khi đầy, đánh số lúc gửi. Chưa công bố hủy hoặc xem trước.

## Kiểm tra

Dùng `PYTHON_DOTENV_DISABLED=1`, `AUTH_MODE=local`, SQLite tạm và provider giả. Chạy `python -m pytest -q tests/test_stream_protocol.py` trên nền chưa sửa. Kỳ vọng thiếu meta v2, thiếu xác nhận ID và xử lý yêu cầu trùng. Sau sửa chạy lại cùng ca và các bộ Góp ý, Viết và sửa, xác thực, chủ dự án, SQLite và kiểm dữ liệu cách ly. Giữ provider để thử đọc sớm, heartbeat 15 giây, ngắt kết nối và kiểm qua proxy.

Từ frontend chạy `pnpm typecheck && pnpm lint && pnpm test && pnpm build && git diff --check`. Thử cờ client tắt và bật, cùng POST với server cũ. Chạy SI-03 và mobile 320, 390 px trên Chrome. Từ gốc đối chiếu `git diff --check origin/dev...HEAD`, `git diff --numstat origin/dev...HEAD`, tự review GitHub và kiểm CI trên SHA cuối.

Đỏ trên `cca162f1aa` với 6 ca thiếu xử lý v2. Trên `5f2c3c0011`, `stream-protocol.cjs` thiếu `stream_version=2`. Sau sửa, 327 ca backend liên quan đều đạt, gồm 10 ca giao thức. Đã thử thêm phiên bản sai, tham số trùng, cùng mã ở hai đường dẫn và thay đổi nguồn. Không có lần gọi provider ngoài dự kiến. Thử riêng 23 đoạn với provider giả. Khi nhóm cuối không hợp lệ, chỉ ghi nhận 20 đoạn. Khi hợp lệ, chốt 23. Gửi lại cùng mã không phát sinh lời gọi.

Chạy `node tests/streaming-acceptance.browser.cjs` và `node tests/stream-metrics.browser.cjs 1` với `streaming_acceptance_fixture.py` trên cổng 3955/8955. Nhả provider sau khi quan sát tiến độ. Đạt 16 ca và 5 luồng đo. Trên `ui_workspace_fixture.py`, chạy `pnpm test:browser:screenplay-mobile` riêng với v1 và v2. Sửa phép so khớp URL trong bài kiểm để kiểm cả đường dẫn lẫn mã lượt khi có query. Giao diện không đổi.

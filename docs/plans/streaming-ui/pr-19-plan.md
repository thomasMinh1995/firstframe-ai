# Streaming UI 19 · Nối Vertex AI với luồng Gemini khi sửa kịch bản
P0 · `feat/vertex-screenplay-stream` → `dev` từ `8027ce73de5b6f150ce48497c0ec64ee5696ed2a` sau PR 18 (#771). Dự toán 335 dòng, tối đa 499. [Issue #785](https://github.com/thomasMinh1995/firstframe-ai/issues/785).

Closes #785

## Phạm vi
Chỉ cho xem trước khi Sửa trong Trợ lý v2, ở `screenplay_generation` với `SceneWritingResult` hoặc `BlockRevisionResult`. Build với `NEXT_PUBLIC_ASSISTANT_STREAM_V2` và `NEXT_PUBLIC_SCREENPLAY_PREVIEW` bằng `true`. Ở máy chủ bật `FIRSTFRAME_ASSISTANT_STREAM_V2`, `FIRSTFRAME_SCREENPLAY_PREVIEW`, `FIRSTFRAME_STRUCTURED_STREAM`, `FIRSTFRAME_STREAM_BLOCKS` và `FIRSTFRAME_VERTEX_STREAM=true`. Mặc định tắt. Tắt cờ riêng cho lượt mới để quay lui, giữ GET đối chiếu.

Dùng [streamGenerateContent](https://cloud.google.com/vertex-ai/generative-ai/docs/reference/rest/v1/projects.locations.publishers.models/streamGenerateContent) với ADC trên đúng dự án, vùng global và model. Dùng lại SSE, kiểm an toàn, giới hạn lượt gọi và usage của #771. Xác thực và đọc dùng chung thời hạn. Không ghi token, đường dẫn dự án hoặc đầu vào. Chỉ đặt `FIRSTFRAME_VERTEX_PREVIEW_MODEL` trùng model khi đã xác minh cả kiểm duyệt sớm và proxy chuyển từng khối. Nếu chưa kiểm hoặc proxy dồn gói, để trống và giữ tiến độ đến kết quả cuối. Cờ Gemini Developer độc lập.

## Nghiệm thu
Chạy `python -m pytest -q tests/test_vertex_stream.py` từ backend trên nền trước khi sửa. Dự kiến chỉ nhận generateContent và thiếu khối trước khi nhả phần cuối. Chạy lại nguyên ca sau sửa. Thử token hết hạn và xác thực chậm, UTF-8 bị chia, 403/429/5xx, ngắt, hủy, chặn muộn và đóng kết nối. So khối, kết quả và usage với Gemini v1. Kiểm thêm `test_vertex_transport.py`, `test_gemini_backend.py` và `test_gemini_stream.py`. Với Caddy và danh tính giả, chỉ nhả phần tiếp theo khi đã nhận được khối hoàn chỉnh và GET còn pending.

Giữ bản gốc, thu hồi khối tạm khi lỗi. Dùng SQLite, dataset và ảnh tạm riêng, `PYTHON_DOTENV_DISABLED=1`, transport giả. Đo thăm dò adapter sau khởi động, 30 lượt hoàn tất giữ đuôi 120 ms và 30 lượt dừng, báo p50/p95 và số lần gọi. Không gọi model thật hoặc kích hoạt trên staging.

Từ frontend chạy `npm ci`, `pnpm typecheck && pnpm lint && pnpm test && pnpm build && git diff --check`, `node tests/assistant-preview.browser.cjs`, `pnpm test:browser:screenplay-mobile` và `node tests/streaming-acceptance.browser.cjs` không lọc với fixture tương ứng. Từ gốc chạy `git diff --check origin/dev...HEAD` và `git diff --numstat origin/dev...HEAD`. Kiểm mô tả, mở nháp, tự review và kiểm CI trên head đã xác minh.

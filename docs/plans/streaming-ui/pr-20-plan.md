# Streaming UI 20 · Đọc luồng OpenAI Responses khi sửa kịch bản
P1 · `feat/openai-screenplay-stream` → `dev` từ `8027ce73de5b6f150ce48497c0ec64ee5696ed2a` sau PR 16 (#766). Dự toán 350 dòng, tối đa 499. [Issue #786](https://github.com/thomasMinh1995/firstframe-ai/issues/786).

Closes #786

## Phạm vi
Chỉ cho xem trước khi Sửa trong Trợ lý v2, ở `screenplay_generation` với `SceneWritingResult` hoặc `BlockRevisionResult`. Build với `NEXT_PUBLIC_ASSISTANT_STREAM_V2` và `NEXT_PUBLIC_SCREENPLAY_PREVIEW` bằng `true`. Ở máy chủ bật `FIRSTFRAME_ASSISTANT_STREAM_V2`, `FIRSTFRAME_SCREENPLAY_PREVIEW`, `FIRSTFRAME_STRUCTURED_STREAM`, `FIRSTFRAME_STREAM_BLOCKS` và `FIRSTFRAME_OPENAI_STREAM=true`. Mặc định tắt. Tắt cờ riêng cho lượt mới để quay lui, giữ GET đối chiếu.

Dùng [Responses của SDK](https://developers.openai.com/api/docs/guides/streaming-responses#read-the-responses), giữ model, nhiệt độ, JSON, `store=False` và hạn chót. Chỉ nhận `response.output_text.delta`, bỏ suy luận và metadata. Kiểm phản hồi hoàn tất, văn bản và schema trước khi xác nhận. Không nối bản tổng kết, tự retry hay ghi usage hai lần. Nếu chưa hỗ trợ streaming, chọn đường cũ trước khi gửi.

## Nghiệm thu
Chạy `python -m pytest -q tests/test_openai_stream.py` từ backend trên nền trước khi sửa. Dự kiến chỉ nhận responses.create đồng bộ và thiếu khối trước khi nhả phần cuối. Chạy lại nguyên ca sau sửa. Thử nhiều delta, sự kiện công cụ, từ chối, thiếu kết quả, lỗi muộn, ngắt, hủy và đóng stream. So với v1 bằng fixture chung. Chỉ một lượt và một trace usage. Kiểm thêm `test_openai_provider.py`, `test_stream_preview.py` và `test_structured_stream.py`.

Giữ bản gốc, thu hồi khối tạm khi lỗi. Dùng SQLite, dataset và ảnh tạm riêng, `PYTHON_DOTENV_DISABLED=1`, transport giả. Đo thăm dò adapter sau khởi động, 30 lượt hoàn tất giữ đuôi 120 ms và 30 lượt dừng, báo p50/p95 và số lần gọi. Không gọi model thật hoặc kích hoạt trên staging.

Từ frontend chạy `npm ci`, `pnpm typecheck && pnpm lint && pnpm test && pnpm build && git diff --check`, `node tests/assistant-preview.browser.cjs`, `pnpm test:browser:screenplay-mobile` và `node tests/streaming-acceptance.browser.cjs` không lọc với fixture tương ứng. Từ gốc chạy `git diff --check origin/dev...HEAD` và `git diff --numstat origin/dev...HEAD`. Kiểm mô tả, mở nháp, tự review và kiểm CI trên head đã xác minh.

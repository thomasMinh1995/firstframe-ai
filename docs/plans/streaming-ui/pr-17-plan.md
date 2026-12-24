# Streaming UI 17 · Đọc luồng Ollama khi tạo phương án sửa kịch bản
Tính năng P0 · `feat/ollama-screenplay-stream` → `dev` từ `ad101f858a8c2a8a0bab3301506ca481e2c7c19c` sau #741, #756 và #766. [Issue #767](https://github.com/thomasMinh1995/firstframe-ai/issues/767) · [Nghiệm thu](pr-17-body.md). Dự toán 355 dòng, tối đa 499.

## Phạm vi
Chỉ thử Sửa trong Trợ lý v2, bật `NEXT_PUBLIC_ASSISTANT_STREAM_V2=true` và `NEXT_PUBLIC_SCREENPLAY_PREVIEW=true` khi build giao diện. Máy chủ cần `FIRSTFRAME_ASSISTANT_STREAM_V2=true`, `FIRSTFRAME_SCREENPLAY_PREVIEW=true`, `FIRSTFRAME_STRUCTURED_STREAM=true`, `FIRSTFRAME_STREAM_BLOCKS=true` và `FIRSTFRAME_OLLAMA_STREAM=true`. Hỗ trợ trực tiếp `SceneWritingResult` và `BlockRevisionResult` ở `screenplay_generation`. Giữ mặc định tắt. Không gửi lại prompt. Tắt cờ riêng để quay lui cho lượt mới.

Dùng [POST /api/chat](https://docs.ollama.com/api/chat) với cùng tham số, chỉ đổi `stream`. Đọc [NDJSON](https://docs.ollama.com/api/streaming) theo dòng giới hạn dung lượng, chỉ lấy `message.content`. Bỏ suy luận. Đóng khi hủy, quá hạn, lỗi hoặc xong. Chỉ chấp nhận một kết thúc hợp lệ và kết quả đúng schema. Đo số POST, thời gian đến văn bản, khối, kết quả và dừng. Thử thêm với model đã cài trên loopback và văn bản mẫu.

Hai nhánh 17 và 18 có cùng tệp `provider_stream.py`. Kiểm riêng từng nhánh và ghép thử cả hai thứ tự. Mỗi yêu cầu có kết nối riêng. Kiểm hủy trong khi chờ và khi chỉ nhận suy luận. Giới hạn toàn bộ phản hồi thành công 16 MiB kể cả siêu dữ liệu. Đọc tối đa 64 KiB để phân loại HTTP 429/503.

## Kiểm tra
Từ backend chạy `python -m pytest -q tests/test_ollama_stream.py` trước khi sửa. Giữ phần cuối trên transport giả, dự kiến Ollama gửi stream=false và thiếu khối sớm. Chạy lại cùng ca sau sửa. Kiểm thêm `tests/test_ollama_provider.py`, `tests/test_stream_preview.py`, `tests/test_structured_stream.py` và `tests/test_stream_blocks.py`, gồm cờ tắt, UTF-8 phân mảnh, EOF, hủy, giới hạn, đối chiếu v1 và số lần gọi.

Dùng SQLite mới, dataset và ảnh tạm, `PYTHON_DOTENV_DISABLED=1 AUTH_MODE=local`. Từ frontend chạy `npm ci` theo lockfile, `pnpm typecheck && pnpm lint && pnpm test && pnpm build && git diff --check`. Kiểm fixture QA với `node tests/assistant-preview.browser.cjs`, `pnpm test:browser:screenplay-mobile` ở 320/390 px và `node tests/streaming-acceptance.browser.cjs` không lọc. Từ gốc kiểm `git diff --check origin/dev...HEAD` và `git diff --numstat origin/dev...HEAD`. Mở nháp, tự review toàn bộ diff và theo dõi CI trên head cuối.

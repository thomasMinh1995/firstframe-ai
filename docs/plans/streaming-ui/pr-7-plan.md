# Streaming UI 07 · Dừng Góp ý và Sửa tại điểm an toàn

Tính năng P0 · `feat/assistant-cancel-worker` → `dev` từ `4d64ac15fd4f00f5e4fe88d9b75acf78b5734792` sau squash #711 · [Issue #715](https://github.com/thomasMinh1995/firstframe-ai/issues/715) · [Nghiệm thu](pr-7-body.md). Dự toán 455 dòng, tối đa 499.

Bật khả năng dừng của Góp ý và Viết & sửa trên v2. Kiểm trước khi gửi, sau khi nhận, giữa các nhóm và trong giao dịch lưu. Lệnh thắng phải chuyển đúng mục đang chờ thành `discarded` cùng lúc với xác nhận `cancelled`. Lưu thắng giữ kết quả thật. Không thay đổi nội dung tác giả, lượt khác, PDF hoặc luồng v1. Dừng khác với Bỏ phương án và đóng tab.

Giữ lượt đang dừng đến khi lời gọi đồng bộ kết thúc. Đóng luồng sớm nếu provider hỗ trợ. Ghi nhận đúng một lần phần việc đã thực hiện. Giữ cờ `FIRSTFRAME_STREAM_CANCEL=false` để quay lui cho lượt mới. Chỉ squash sau khi tự review và CI đạt.

## Kiểm tra

Trong backend cách ly, dùng `PYTHON_DOTENV_DISABLED=1 AUTH_MODE=local python -m pytest -q tests/test_assistant_cancel.py` trên nền chưa sửa. Dùng SQLite, dataset tạm, provider giả và hai client. Kỳ vọng thiếu khả năng dừng, lệnh bị từ chối, nhóm kế tiếp vẫn chạy hoặc kết quả vẫn được ghi. Sau sửa giữ cùng kỳ vọng, kiểm thêm `test_screenplay_review_priority.py`, `test_screenplay_revisions.py`, `test_screenplay_writing.py`, bộ luồng, xác thực, chủ dự án, ghi vết và cách ly. Thử ngắt trước và sau meta, hủy khi provider lỗi, dừng cạnh tranh với lưu và mở lượt mới.

Từ frontend chạy `pnpm typecheck && pnpm lint && pnpm test && pnpm build && git diff --check`. Dùng Chrome và fixture cách ly với `pnpm test:browser:screenplay-mobile` ở 320, 390 px và `node tests/streaming-acceptance.browser.cjs` không lọc ca. Kiểm `git diff --check origin/dev...HEAD` và `git diff --numstat origin/dev...HEAD` từ gốc. Đối chiếu toàn bộ diff GitHub, tự review và kiểm CI trên SHA cuối.

# Streaming UI 08 · Đưa nút Dừng vào Trợ lý

Tính năng P0 · `feat/assistant-stop-ui` → `dev` từ `73816282af967aaa0e28d6526075a0d7434fb913` sau squash #718 · [Issue #716](https://github.com/thomasMinh1995/firstframe-ai/issues/716) · [Nghiệm thu](pr-8-body.md). Dự toán 395 dòng, tối đa 499.

Chỉ thêm điều khiển cho hai luồng Trợ lý v2 có meta hợp lệ và khả năng `cancel`. Giữ mặc định v1. Bật `NEXT_PUBLIC_ASSISTANT_STREAM_V2=true` và cho phép tắt riêng bằng `NEXT_PUBLIC_ASSISTANT_STOP=false`. Dừng bằng một POST theo mã lượt, đọc lại bằng GET, không tự gửi lại. Tách thu gọn, chờ xác nhận, đã dừng, mất phản hồi và hoàn thành trước. Không đổi cảnh đang xem, bản sửa, tiêu điểm hay lựa chọn PDF. Chỉ đo thời gian QA cục bộ. Giữ PR ở dạng nháp.

Dùng nội dung FirstFrame từ `seedScreenplay` của bộ thử Workspace, dự án Lá thư ngày mưa với cảnh bếp và mái hiên, lời Việt dài nhiều dòng. Theo DESIGN.md, dùng bố cục và màu nút, chữ, viền, focus hiện tại trong Trợ lý. Kiểm Việt và Anh ở desktop, 320 và 390 px. Kiểm Tab, Shift+Tab, Enter, Esc, thu gọn, đổi cảnh, vùng nhập bị khóa, tương phản, giảm chuyển động và cuộn.

## Kiểm tra

Tạo SQLite và thư mục riêng với `PYTHON_DOTENV_DISABLED=1 AUTH_MODE=local`. Chạy `backend/tests/ui_workspace_fixture.py` cùng provider giả. Chạy `node tests/assistant-stop.browser.cjs` trong frontend với bản QA v2, bật chọn ngôn ngữ, `FIRSTFRAME_QA_DIRECTORY` do fixture cung cấp. Giữ provider sau meta và tìm Dừng bằng bàn phím trên SHA nền. Kỳ vọng đỏ do thiếu nút, chạy lại sau khi sửa. Kiểm lệnh đôi, mất phản hồi, lưu trước và lượt mới. Chạy `stream-control.cjs` qua `pnpm test`. Chạy `ui-language.browser.cjs` khi bật và với `--disabled` khi tắt, thêm `writing-language.browser.cjs` khi bật.

Từ frontend chạy `pnpm typecheck && pnpm lint && pnpm test && pnpm build && git diff --check`. Dùng Chrome và fixture cách ly với `pnpm test:browser:screenplay-mobile` ở 320, 390 px và `node tests/streaming-acceptance.browser.cjs` không lọc ca. Kiểm `git diff --check origin/dev...HEAD` và `git diff --numstat origin/dev...HEAD` từ gốc. Đối chiếu toàn bộ diff GitHub, tự review và kiểm CI trên SHA cuối.

## Bằng chứng

Trên nền `73816282af`, kiểm render bằng `stream-control.cjs` báo thiếu Dừng góp ý. Chrome cũng hết thời gian chờ nút này sau khi nhận v2. Cả hai ca đạt sau khi nối điều khiển. Thử mở Trợ lý và nhấn Tab ngay phát hiện tác vụ ở khung hình kế tiếp có thể lấy lại tiêu điểm. Đã giữ tiêu điểm khi người dùng di chuyển vào vùng tiến trình.

Đặt `TOUR_TEST_URL` và `NEXT_PUBLIC_API_BASE_URL` theo cổng local của bản build và fixture. Bật `NEXT_PUBLIC_ENABLE_UI_LANGUAGE=true` khi build. Kiểm mỗi chế độ bằng hai công cụ, hai ngôn ngữ, ở 320, 390 và 1280 px với giảm chuyển động.

- `node tests/assistant-stop.browser.cjs` và `node tests/assistant-stop.browser.cjs --keyboard` kiểm chuyển cảnh, Tab hai chiều, Enter, Esc, bấm đôi, mất phản hồi, được lưu trước, PDF và lượt tiếp theo. Mỗi lần chạy có 14 ca. Kiểm thêm nút cao tối thiểu 44 px, không tràn ngang, viền tiêu điểm rõ.
- `node tests/assistant-stop.browser.cjs --legacy` với từng cấu hình trả v1, v2 không công bố `cancel` và bản build tắt nút, mỗi cấu hình 12 ca. Mỗi lượt tạo đúng một lần và gửi 0 POST hủy.
- `node tests/stream-metrics.browser.cjs 1` kiểm năm luồng. Để đo dừng riêng, bật `window.__ffStreamMetrics` bằng mảng rỗng trước khi tải trang. Giữ provider bằng `hold_provider_stage=assistant`. Bấm Dừng, đo tới khung hình đầu có `data-state=stopping`, xác nhận GET trả `cancel_requested` rồi nhả qua `/__test/control`. Dùng cùng đồng hồ `performance.now()` để đối chiếu thời điểm nhả với `start + stopAt + stopMs`. Bỏ một lượt khởi động cho mỗi công cụ, lấy trung vị và p95 theo thứ hạng trên 30 mẫu còn lại. Xem bảng số đo trong thân PR.
- Bản ghép thử với `dev` tại `16a1025ab8` đạt 354 ca bằng `python -m pytest -q` trong backend với các tệp dưới đây. Kiểm lại cả hai lượt Chrome trên bản ghép này. Chrome hết thời gian khởi động trước lần kiểm chuột đầu tiên. Chạy riêng lại cùng lệnh đạt 14/14 ca.

```sh
python -m pytest -q \
  tests/test_assistant_cancel.py tests/test_stream_control.py \
  tests/test_stream_protocol.py tests/test_stream_operations.py \
  tests/test_screenplay_review.py tests/test_screenplay_writing.py \
  tests/test_screenplay_revisions.py tests/test_authentication.py \
  tests/test_project_ownership.py tests/test_test_environment_isolation.py \
  tests/test_moment_plan.py tests/test_draft_writer_repair.py \
  tests/test_outline_action_sequence.py tests/test_author_action_sequence.py \
  tests/test_writer_repair_contract.py
```

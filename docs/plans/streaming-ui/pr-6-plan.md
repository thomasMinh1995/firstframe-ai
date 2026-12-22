# Streaming UI 06 · Tra trạng thái và yêu cầu dừng

Tính năng P0 · `feat/stream-operation-control` → `dev` tại `57dab2597b53de1e73d9706bfc0425d316c3d619` sau squash #703 · [Issue #702](https://github.com/thomasMinh1995/firstframe-ai/issues/702) · [Nghiệm thu](pr-6-body.md). Dự toán ban đầu 365 dòng, tối đa 499. Bổ sung kiểm thử nâng cấp, lỗi dọn dẹp và dừng trước header. Giữ PR nháp.

Thêm GET `/api/projects/{project_id}/operations/{request_id}` và POST cùng đường dẫn có hậu tố `/cancel`. Kiểm chủ và dự án, chỉ trả trạng thái công khai, không gọi AI hay dùng hạn mức tạo. Ghi khả năng dừng tại lúc nhận lượt, mặc định tắt cho bản ghi cũ. Lệnh lặp an toàn. Khi ghi và dừng cạnh tranh, giữ đúng kết quả trong SQLite.

Worker đọc yêu cầu dừng qua ngữ cảnh riêng từng lượt. Chỉ phát một terminal `cancelled` trên v2 sau khi worker đã dọn dẹp và lưu xác nhận. Ngắt trình duyệt không xác nhận dừng. Chỉ handler thử nghiệm hỗ trợ dừng trong PR này. PR 7 sẽ xử lý các điểm dừng và bản ghi tạm của Trợ lý. PR 8 phụ trách nút Dừng.

## Kiểm tra

Từ backend chạy `PYTHON_DOTENV_DISABLED=1 AUTH_MODE=local python -m pytest -q tests/test_stream_control.py` trong worktree sạch, SQLite và dataset tạm, provider giả. Trên nền chưa sửa, GET và POST trả 404 cho lượt hợp lệ. Sau sửa chạy lại cùng ca và thêm `test_stream_operations.py`, `test_stream_protocol.py`, `test_authentication.py`, `test_project_ownership.py` cùng các bộ SQLite, kịch bản và cách ly. Thử hai kết nối, đọc lại sau mất kết nối, nâng cấp DB cũ và tắt cờ khi đang chạy.

Từ frontend chạy `pnpm typecheck && pnpm lint && pnpm test && pnpm build && git diff --check`, gồm `stream-protocol.cjs`. Kiểm tra SI-03 không lọc ca và mobile 320/390 px với fixture cách ly. Từ gốc chạy `git diff --check origin/dev...HEAD` và `git diff --numstat origin/dev...HEAD`. Đối chiếu diff GitHub, review và toàn bộ CI ở SHA cuối.

## Bằng chứng

Trên `57dab2597b`, GET và POST cho lượt đã đăng ký đều trả 404, kho và handler chưa nhận tùy chọn dừng. Qua Caddy dùng cấu hình staging trên cổng 3968/8968, giữ worker thử ở mốc 20/23 đoạn, gửi đồng thời 4 lệnh dừng rồi nhả từng bước. Thử cả client còn đọc và client tự ngắt. GET sau khi mở lại đều khớp kết quả trong SQLite. Chạy song song 12 worker, yêu cầu dừng chỉ đến đúng lượt.

Hai ca hồi quy bổ sung từng thất bại trong lúc thử. Nếu dọn dẹp gặp xung đột, lượt vẫn chờ xác nhận. Khi SQLite từ chối ghi, worker chỉ xác nhận dừng nếu lệnh đang chờ khớp với mã của mình. Nếu việc chuẩn bị lỗi sau khi nhận lệnh, giữ mã HTTP ban đầu. Đã thử qua proxy, cùng HTTP 409 và GET trả `cancelled` nếu dừng thắng hoặc `failed` khi không có lệnh.

Trên Chrome 320 và 390 px chạy `pnpm test:browser:screenplay-mobile` với `ui_workspace_fixture.py`. Chạy `node tests/streaming-acceptance.browser.cjs` và `node tests/stream-metrics.browser.cjs 1` với `streaming_acceptance_fixture.py`, v2 bật trên 3965/8965. Đạt đủ 16 ca SI-03 và 5 luồng đo. Không thay đổi bố cục hoặc chuỗi giao diện.

Một lần chạy cùng bộ mobile và toàn bộ backend bị timeout 2 giây ở `test_checkpoint_arrives_while_critic_is_blocked_and_survives_disconnect[False-True]`. Chạy riêng bộ checkpoint đạt 14/14 trên cả nền và nhánh này. Lặp bốn biến thể sáu lần đạt 24/24 và chạy lại bộ liên quan đạt 381/381. Thử thêm 300 luồng v1, 7.200 sự kiện tiến độ và ngắt một nửa sau checkpoint, không mất hoặc đảo sự kiện. Giữ nguyên timeout.

Closes #342

Áp dụng [metric v1](https://github.com/thomasMinh1995/firstframe-ai/blob/dev/docs/evaluations/screenplay-quality-rubric-v1/README.md) cho từng lượt QA và gắn kết quả với trace.

- Nhánh `evaluation/score-scene-continuity-metric-v1` → `dev`, base `ae71d45c6a9ff0368b5b2169ace3bfdbe007eba1`. Tổng 499 dòng thêm và xóa.
- `python -m pytest -q tests/test_metric_v1.py` trên dev có 34 ca trượt vì thiếu module. Tự review bắt thêm bốn lỗi khi Story Plan, dàn cảnh hoặc Writer thiếu đầu ra. Sau sửa đạt 34/34, cùng bộ kiểm trace đạt 65/65. Kiểm được thứ tự ở dàn cảnh và giữ riêng phần chưa xác minh.
- `python -m pytest -q` đạt 1223, bỏ qua một ca lịch sử. SQLite tạm, tắt dotenv. Hai luồng SDK với bộ nhận cách ly khớp 6/6 bước mỗi luồng. Thiếu phiếu đọc vẫn chưa xác minh liền mạch. Hai phim lưu trước có 4/4 điểm dừng đúng ở Writer, thiếu bản chọn PDF và thời gian đọc.
- `pnpm typecheck && pnpm lint && pnpm test && pnpm build && git diff --check` đạt, 37 bộ frontend và 48/48 ca mobile. `bash deploy/staging/smoke.sh` bắt lỗi image thiếu `scripts.workflow_readback` trên dev và đạt sau khi bổ sung riêng lệnh đọc trace. Chấm ở máy QA, không gọi model.

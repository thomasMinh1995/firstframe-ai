Closes #342

Áp dụng [metric v1](https://github.com/thomasMinh1995/firstframe-ai/blob/dev/docs/evaluations/screenplay-quality-rubric-v1/README.md) cho từng lượt QA và gắn kết quả với trace.

- Nhánh `evaluation/score-scene-continuity-metric-v1` → `dev`, base `ae71d45c6a9ff0368b5b2169ace3bfdbe007eba1`. Tổng 491 dòng thêm và xóa.
- `python -m pytest -q tests/test_metric_v1.py` trên dev có 30 ca trượt vì thiếu module. Bản đầu lọt lỗi đảo thứ tự ở hai bản dàn cảnh và vấp dẫn chứng trống. Sau sửa đạt 30/30, cùng bộ kiểm trace đạt 61/61.
- `python -m pytest -q` đạt 1219, bỏ qua một ca lịch sử. SQLite tạm, tắt dotenv. Hai luồng SDK với bộ nhận cách ly khớp 6/6 bước mỗi luồng. Thiếu phiếu đọc vẫn chưa xác minh liền mạch. Hai phim lưu trước có 4/4 điểm dừng đúng ở Writer, thiếu bản chọn PDF và thời gian đọc.
- `pnpm typecheck && pnpm lint && pnpm test && pnpm build && git diff --check` đạt, 37 bộ frontend và 48/48 ca mobile. Không gọi model, không đưa phiếu riêng vào Git.

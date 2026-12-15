## Chấm lại sáu ca phim gia đình bằng phiếu v1.1

Closes #405

`feat/score-family-films-with-rubric-v1-1` → `dev` trên `25be50851d7a2b74676952184f76082a6c2c4948`. Bước 03 đối chiếu nguồn rồi bước 04 chấm cùng bản lưu của #353 sau khi rà #356. Công cụ QA độc lập. Giữ nguyên v1, dữ liệu riêng A/B, ứng dụng và billing Gemini.

- [Hướng dẫn, ảnh và GIF](https://github.com/thomasMinh1995/firstframe-ai/blob/feat/score-family-films-with-rubric-v1-1/docs/evaluations/screenplay-quality-rubric-v1-1/README.md). 6 phiếu mới và 40 cũ tái lập đúng v1. Chỉ 5/290 nhãn đổi, đều là thao tác khâu cúc ở cảnh 2. Không đổi 65 dòng điểm dừng. Báo cáo #385 còn nháp vì chỉ xuất được hai PDF.
- RED → GREEN trên checkout cách ly với SQLite tạm, tắt dotenv. Từ backend chạy `python -m pytest -q tests/test_metric_v1_1.py` có 19 lỗi thiếu metric_v1_1 trên dev và 19 đạt sau khi sửa. Tự rà phát hiện lỗi tự gán người chấm cũ, đã yêu cầu ghi người chấm mới.
- `python -m pytest -q tests/test_metric_v1_1.py tests/test_metric_v1.py tests/test_benchmark_diff.py tests/test_golden_run_evidence.py` đạt 92. `python -m pytest -q` đạt 2.564, bỏ qua 1 ca lịch sử, 7 cảnh báo.
- Từ frontend chạy `pnpm typecheck && pnpm lint && pnpm test && pnpm build && git diff --check` đạt 39 bộ. Fixture mobile 320/390 px đạt 48/48. Kiểm liên kết và ảnh. Kiểm `git diff --check origin/dev...HEAD` và `git diff --numstat origin/dev...HEAD`. Tổng cộng 417 dòng thêm, 0 xóa.

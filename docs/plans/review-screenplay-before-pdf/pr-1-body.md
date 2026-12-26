Refs #804

## Kiểm bản đã chọn

`feat/review-screenplay-before-pdf` → `dev` từ `c66f52beb23dd6a2319287ccef42038d22dbf1a0`. [Kế hoạch](https://github.com/thomasMinh1995/firstframe-ai/blob/feat/review-screenplay-before-pdf/docs/plans/review-screenplay-before-pdf/plan.md). Dự kiến 450–490 dòng.

- Chạy `python -m pytest -q tests/test_print_review.py` trên nền và sau sửa. Trước sửa chưa có kiểm tra nguồn trước in hoặc bằng chứng khối theo trang. Sau sửa phải phát hiện sai phiên bản, lệch chữ và lời sai nhịp nhưng giữ nguyên bản chọn.
- Chạy `python -m pytest -q tests/test_performable_scene_time.py tests/test_screenplay_pdf.py tests/test_frozen_pdf_language.py tests/test_metric_v1.py tests/test_metric_v1_1.py tests/test_golden_run_evidence.py` cùng bộ mới.
- Chạy `pnpm typecheck && pnpm lint && pnpm test && pnpm build`, kiểm mobile 320/390 px, `git diff --check origin/dev...HEAD` và phát lại từng đợt đã lưu. Tách lỗi bắt buộc, cảnh báo và phần chưa xác minh.

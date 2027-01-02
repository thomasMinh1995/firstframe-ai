## Nghiệm thu Chiếc khóa kéo trên giao diện staging

Refs #352 · `docs/verify-fresh-screenplay-on-staging` → dev `f3d2fbc7f905387ad6b4ba1686e4006e0901cd27` · Dự toán 200 dòng.

Giữ PR nháp. [Báo cáo hai lượt](https://github.com/thomasMinh1995/firstframe-ai/blob/docs/verify-fresh-screenplay-on-staging/docs/plans/family-film-workflow-reliability/staging-352.md) trên đúng release dev. Năm phản hồi gốc của bản 2–3 phút và một phản hồi của bản 301 giây khớp trace. Phát lại kiểm đúng đầu vào, prompt và schema của Critic và hai lần sinh dàn cảnh. Bộ kiểm đếm thiếu lần kéo bằng tay phải. Lượt 301 giây gặp HTTP 503 ở Story Plan. Không có Writer hoặc PDF để nghiệm thu. Gemini đã được tắt lại, không gắn billing.

- `python -m pytest -q tests/test_metric_v1.py tests/test_golden_run_evidence_staging.py`. PR tài liệu, RED/GREEN không áp dụng. 62/62 kiểm thử metric và bằng chứng đạt. Nghiệm thu sản phẩm #352 còn mở.
- Dùng checkout sạch, tắt dotenv, SQLite và dữ liệu QA tạm. Frontend đạt typecheck, lint, 39 bộ test, build và git diff --check. Đối chiếu bằng chứng và liên kết. Tự review diff trên GitHub và kiểm đúng SHA trước khi squash.
- Giới hạn diff. Tổng 61 dòng (thêm 56, xóa 5). Đã chạy `git diff --check origin/dev...HEAD` và `git diff --numstat origin/dev...HEAD`.

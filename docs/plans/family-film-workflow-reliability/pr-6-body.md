## Nghiệm thu Chiếc khóa kéo trên giao diện staging

Closes #352 · `docs/verify-fresh-screenplay-on-staging` → `dev` · Dự toán 200 dòng

QA tài liệu, đỏ và xanh không áp dụng. Kiểm Google Login bằng tài khoản thường, sinh mới qua giao diện không góp ý tay, đúng 9/9 mốc v1 và 2/2 điểm dừng. So SHA, Langfuse, bản chọn và PDF. Tách lượt 301 giây, giữ ảnh và bằng chứng đã lọc.

- Nền dev ___ · Kiểm `python -m pytest -q tests/test_metric_v1.py tests/test_golden_run_evidence_staging.py` · Trước/sau ___
- Môi trường, kiểm hồi quy và bằng chứng ___
- Tự review, CI và số dòng ___

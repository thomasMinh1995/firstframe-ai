## Nghiệm thu Chiếc khóa kéo qua giao diện staging

Refs #352 · `docs/verify-fresh-screenplay-on-staging` → dev · 180 dòng dự kiến.

Chạy dự án mới bằng tài khoản Google thường, không sửa tay hoặc góp ý. Giữ brief hai cảnh 120–180 giây, tách phép thử 301 giây. Kiểm SHA, bản lưu, trace Langfuse, Writer, bản chọn và PDF. Cần 9/9 mốc v1 và 2/2 điểm dừng. Ghi bước lệch đầu cùng nguyên nhân, không tính dữ liệu thiếu thành điểm 0. Tiếp tục PR nháp #460. Không thay báo cáo #385, giữ billing tắt, lưu ảnh đã lọc cùng từng bước ngoài Git.

Dự kiến kiểm `python -m pytest -q tests/test_metric_v1.py tests/test_golden_run_evidence_staging.py` cùng các yêu cầu trong [kế hoạch](plan.md). Ghi SHA nền, kết quả và kích thước diff khi triển khai.

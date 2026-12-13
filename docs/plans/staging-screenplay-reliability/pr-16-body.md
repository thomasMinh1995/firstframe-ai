Closes #357

## Phạm vi

- `fix/verify-permission-and-repeated-actions-before-writer` → dev, dự toán 468 dòng. Nhận ra lời xin có người nói và cử chỉ, không bỏ qua việc thực hiện hai lần. Kiểm trước khi ghép và khi Writer mở bản lưu.
- Kiểm đỏ và xanh cùng kỳ vọng bằng `python -m pytest -q tests/test_scene_permission_sequence.py`. Ghi SHA dev, bằng chứng và dòng thực tế trước khi mở.
- Chạy bộ liên quan, backend, frontend, mobile trong checkout QA riêng. Xác minh trạng thái điểm dừng và phần chưa đủ dữ liệu ở #385.

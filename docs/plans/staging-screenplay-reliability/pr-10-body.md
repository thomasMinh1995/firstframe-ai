Closes #357

## Đặt lời xin phép và đối đáp đúng lúc nhân vật thực hiện hành động

- `fix/align-spoken-cues-with-approved-actions` → dev, dự toán 480 dòng. Nền và kết quả kiểm cập nhật ở [plan](plan.md) trước khi mở PR.
- Hồi quy `python -m pytest -q tests/test_dialogue_before_action.py`. Kiểm đúng người nói, thời điểm đồng ý và lời phối hợp đúng trước hành động, không lặp lời kể.
- Trước khi đẩy, điền số liệu đỏ và xanh, kết quả kiểm cách ly, diff, liên kết, giới hạn còn lại.

Closes #357

## Dùng thời lượng để phát triển tương tác hai chiều trước điểm dừng

- `fix/develop-two-way-reactions-within-scene-time` → dev, dự toán 459 dòng. Nền và kết quả kiểm cập nhật ở [plan](plan.md) trước khi mở PR.
- Hồi quy `python -m pytest -q tests/test_two_way_scene_development.py`. Tái hiện phản ứng rỗng hoặc lời thoại kể lại việc vừa diễn. Tạo điều kiện cho tương tác hai chiều trước khi cắt.
- Trước khi đẩy, điền số liệu đỏ và xanh, kết quả kiểm cách ly, diff, liên kết, giới hạn còn lại.

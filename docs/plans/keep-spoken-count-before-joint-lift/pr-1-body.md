Refs #725

Nhánh `fix/keep-spoken-count-before-joint-lift` vào `dev`, nền `d6a22cfb620a632cf7c5262dad5a966c5a09cc13`. [Kế hoạch](plan.md).

Kiểm câu trả lời, người đếm và hành động chung. Giữ từng lời đúng một lần qua Writer. Trong backend cách ly chạy `python -B -m pytest -q tests/test_spoken_lift_count.py`. Ghi kết quả trên dev, trên đầu nhánh, số dòng, kiểm tổ hợp, frontend, Chrome, CI và nghiệm thu bằng metric v1, Langfuse trong mô tả PR. Chỉ dùng dữ liệu đã lọc.

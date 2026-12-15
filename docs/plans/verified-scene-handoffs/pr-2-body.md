## Chặn lặp hành động nối cảnh và lời dẫn trước câu cuối

Closes #462 · `fix/prevent-repeated-handoffs-and-dialogue-cues` → dev · 350 dòng dự kiến.

Tái hiện phần chuyển của cảnh một và mở cảnh hai cùng cho một người bước đến, cùng lỗi ghép hai lời dẫn hỏi ở #460. Kiểm điểm nối và lời dẫn trước khi giữ cảnh qua lần sửa. Giữ đúng người nói, người nhận, câu khóa, hành động đã đạt và thứ tự. Phân biệt lặp thật với hai người khác nhau, hành động còn dự định hoặc các nhịp khác nhau. Không tự xóa tình tiết hợp lệ.

Dự kiến kiểm `python -m pytest -q tests/test_outline_handoff_cues.py tests/test_preserve_valid_scenes.py tests/test_outline_cut_handoff.py` cùng các yêu cầu trong [kế hoạch](plan.md). Ghi SHA nền, kết quả và kích thước diff khi triển khai.

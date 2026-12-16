## Giữ đúng thứ tự và loại thao tác bị ghép hai lần

Refs #297 · `fix/check-action-order-before-screenplay-handoff` → dev · Nền ___ · Dự toán 370 dòng.

Tái hiện ghép trùng một lần đặt áo và lời dẫn báo kết quả trước khi khâu hoặc cắt chỉ. Chặn từ bước đầu có lỗi, giữ phản ứng hợp lệ, lần lặp có chủ ý và câu khóa.

- `python -B -m pytest -q tests/test_performed_action_order.py` · Đỏ ___ · Xanh ___.
- Kiểm hồi quy, đối chứng và môi trường cách ly ___
- Frontend, mobile, diff và số dòng ___
- Phiếu đóng khi đủ nghiệm thu `Closes #297`.

## Phạm vi

Đưa kiểm tra số cảnh, diễn tiến và điểm dừng lên trước Writer. Đề xuất dàn cảnh có một lần sinh lại khi phát hiện lệch mốc. Dữ liệu tác giả và bản lưu vẫn được dùng để sửa cảnh.

## Kiểm chứng

- RED trên `8b01981` · Sáu hồi quy cho vượt mốc, sai người nói, không sinh lại và sai số cảnh đều đỏ.
- GREEN · 84 test liên quan xanh. Suite backend 1031 đạt, 1 bỏ qua trước khi bổ sung chỉnh câu thông báo. Frontend typecheck, lint, 37 suite, build và diff xanh.
- Browser mobile QA · 46/46 tại 320 và 390 px bằng SQLite tạm và dotenv tắt.
- Số dòng thêm + xóa · 323

Closes #297

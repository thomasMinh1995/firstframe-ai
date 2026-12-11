# Bàn giao ràng buộc từng cảnh từ brief đến dàn cảnh (#328)

Fix trên `fix/preserve-scene-cut-constraints-from-brief` vào `dev`. Baseline `c222dbfcc92a050e37b45db227d9eab0100d2c30`. Dự toán 180 dòng thêm và xóa cho PR.

- Dùng lại snapshot nguồn tác giả của Story Plan đã chọn. Gom chỉ dẫn nguyên văn theo cảnh, gồm hành động đến trước mốc, số cảnh, trạng thái và câu khóa. Chỉ lấy ràng buộc khi tác giả đã nêu. Dàn cảnh giữ quy tắc kiểm hiện có và nhận các chỉ dẫn theo cảnh ngay cả khi Story Plan bỏ sót.
- Đọc các chỉ dẫn có số cảnh từ brief, ràng buộc và câu làm rõ. Bản đã lưu tiếp tục dùng snapshot nguồn đã có. Số cảnh và câu kết tiếp tục dùng cổng hiện hành.
- RED rồi GREEN bằng `PYTHON_DOTENV_DISABLED=1 AUTH_MODE=local python -m pytest -q tests/test_outline_cut_handoff.py` trong backend. Test ghi lại request thật của endpoint sinh dàn cảnh. RED khi hai yêu cầu về thứ tự và trạng thái của cảnh hai thiếu trong trường theo cảnh. GREEN khi request chuyển đúng nguyên văn các yêu cầu của cả hai cảnh và nhận chỉ dẫn từ bản nguồn đã lưu.
- Kiểm pytest backend, chuỗi kiểm frontend và browser mobile 320/390 px. SQLite và dataset lưu tạm. Cập nhật bằng chứng vào thân PR. Tự review, chờ CI đúng head rồi squash. #329 phụ thuộc thay đổi này. #330 nghiệm thu sau #329.

## Kết quả kiểm trước PR

- RED trên `c222dbf`: HTTP 200 nhưng request thiếu `author_scene_requirements` ở test hồi quy.
- GREEN: 8 test handoff đạt, toàn backend 1.039 đạt và 1 bỏ qua. Typecheck, lint, 37 suite frontend và build đạt. Mobile 48/48.

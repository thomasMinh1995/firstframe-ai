# Giữ tính liền mạch của ảnh cảnh

Issue #298. Nhánh `fix/scene-sketch-continuity`, base `dev` `5728f17a518a4bd8b21a1c2b09b6dcd9ba733777`. Dự toán tối đa 340 dòng.

- Thu đầu vào tạo ảnh về nguồn đã lưu cho cảnh đích. Giữ người có mặt và ghi chú tạo hình của bối cảnh liên tiếp. Ưu tiên thay đổi do tác giả đã lưu.
- Review plan bổ sung tình huống người đến sau, người im lặng và vật đổi trạng thái. Dùng bước duyệt ảnh đã có để chấm hình thật. Chụp ảnh từ bản kịch bản được chọn để xuất.
- Kiểm `PYTHON_DOTENV_DISABLED=1 python -m pytest -q tests/test_scene_sketch_continuity.py` từ `backend/`. Dev đỏ vì đưa brief vào ảnh đầu ở Dàn cảnh và thiếu mô tả bối cảnh ở Kịch bản. Bản sửa cần hai đường dẫn có đúng người và dùng lại ghi chú đúng nơi. Kiểm backend, frontend và mobile.
- Chạy hai brief đến PDF kèm ảnh cùng bản sửa #297. Lấy cả ảnh Dàn cảnh và Kịch bản, đối chiếu PNG và bản xuất.
- Review lượt thật thấy mục tiêu cũ trong dàn cảnh có thể mâu thuẫn với vị trí đạo cụ đã duyệt. Đưa yêu cầu khung hình, hành động hiện diện và ghi chú tạo hình vào prompt. Giữ mục tiêu và ý đồ ở bản chữ.

# Viết cảnh ngắn tới điểm dừng

Issue #297. Nhánh `fix/short-film-ending-beats`, base `dev` `5728f17a518a4bd8b21a1c2b09b6dcd9ba733777`. Dự toán tối đa 460 dòng.

- Lưu thứ tự hành động từ dàn cảnh. Giới hạn chi tiết writer theo từng nhịp và dùng phần mềm để ghép lại tới mốc cắt. Giữ câu kết và người nói từ nguồn tác giả.
- Review plan xác định việc đếm số khối chưa đủ và writer có thể đưa hành động tương lai lên trước. Chấm từng hành động, người thực hiện, thứ tự và điểm dừng, rồi đọc thử thời lượng.
- Lượt thật từ chối văn tự do viết lặp mốc hoặc làm sớm hành động. Chuyển sang lựa chọn chi tiết diễn xuất hữu hạn theo hành động, dùng đúng người và tránh lặp chi tiết đã dùng ở cảnh trước.
- Kiểm `PYTHON_DOTENV_DISABLED=1 python -m pytest -q tests/test_short_film_ending.py` từ `backend/`. Dev đỏ vì thiếu mốc hành động trong request. Bản sửa cần đủ mốc đúng thứ tự và chặn chi tiết vượt điểm cắt. Kiểm backend, frontend và mobile trên checkout cách ly.
- Chạy hai brief Việt Nam qua cảnh đã duyệt đến PDF kèm ảnh cùng bản sửa #298. Hai PR có thể triển khai độc lập. Ghi can thiệp lúc duyệt dàn cảnh và giữ bản writer để chấm.

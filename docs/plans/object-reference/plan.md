# Xác minh vật được nhắc lại trong hành động

Refs #725

Một PR fix/review-ambiguous-objects vào dev từ 328467386a9ae5298d4d48e06f95a9480d8f424f sau #842, dự toán 280–420 dòng.
Giữ hành động đã xảy ra nhưng chưa xác định vật ở UNCERTAIN. Kiểm lỗi chắc chắn trước.
Dùng lượt outline_cut_review sẵn có để yêu cầu bằng chứng đúng câu, người, vật và yêu cầu tác giả.
Chỉ làm rõ đại từ trong dàn mới khi có đủ căn cứ rồi kiểm lại dàn. Nếu thiếu căn cứ, nhắm đúng câu trong lượt sửa sẵn có.
Không sửa regex, không tăng lượt, không đổi model. Không sửa nháp đã lưu. Tăng phiên bản chính sách.
Chạy python -m pytest -q tests/test_object_reference.py trên nền để thấy nhầm thiếu hành động rồi chạy lại sau sửa, kiểm toàn bộ backend, frontend và mobile.
Phát lại ngoại tuyến v1 trên cùng dữ liệu #813 và #827, dừng từng chuỗi khi bước hoặc một trong ba mã băm thay đổi.
#704 đạt 44/44. #813 chặn nhầm tối đa 2/9 và lọt tối đa 1/4. #827 hướng tới 0/8 và 0/3, B 2/2. Tách hai cảnh chưa rõ và mọi quyết định đang chờ, không tính thành đạt.
Giữ ca kín ngoài mã nguồn. Không sinh mới. Sau review, CI và squash, kiểm Staging và HTTPS rồi xác minh lại trên SHA dev. Giữ issue mở khi chưa đủ chứng cứ.

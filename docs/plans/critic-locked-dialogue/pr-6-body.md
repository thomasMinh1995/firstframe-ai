# PR 6 · Kiểm lời khuyên của Critic theo quyết định của tác giả

Refs #969

Chặn lời khuyên mâu thuẫn dù mô hình tự đánh giá aligned.
Chạy từ backend, trước và sau sửa, với python -m pytest -q tests/test_critic_locked_dialogue.py.
Hai biến thể phải chuyển từ lọt góp ý sang từ chối công bố, không thử lại.
Giữ riêng lỗi trích sai và nhãn thẻ mơ hồ. Kết quả bị chặn vẫn chưa xác minh.

Phạm vi áp dụng gồm câu trích có chỉ dẫn cắt ngay sau câu và quy ước gọi có chủ thể rõ.
Kiểm cả lời khuyên trước khi bỏ phần không an toàn. Giữ nguyên bộ kiểm nguồn độc lập.
Không sửa prompt, dữ liệu người dùng hay cấu hình mặc định. Không thêm lượt gọi.
Chưa đo tỷ lệ chặn nhầm ngoài bộ hồi quy. Chờ đánh giá độc lập trước khi đóng issue.

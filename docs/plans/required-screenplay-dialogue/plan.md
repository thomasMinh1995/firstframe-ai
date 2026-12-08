# Giữ lời nhờ bắt buộc khi tạo cảnh

- Loại `fix`, issue [#96](https://github.com/thomasMinh1995/firstframe-ai/issues/96), tiếp tục PR #154, nhánh `fix/required-screenplay-dialogue` vào `dev` tại nền `7fd02fee3f088a4b32df43636d66f4eea7eb692b`. Giới hạn 499 dòng toàn PR.
- Khóa ca H02 trước khi sửa: lời Luân phải ở khối thoại, hướng tới Tín và đứng trước hành động Tín dời chậu. Giữ điểm cắt ở bánh trước chưa qua vạch. Dùng nguồn tác giả đã xác nhận để ràng buộc lời nhờ. Giữ cách xử lý hiện hành cho lời thoại tùy chọn và sửa từng đoạn.
- RED trên dev: phát lại đầu ra đã sai H02 và kết quả bỏ sót lượt thoại. GREEN dùng đúng ca kiểm, gồm ca đúng có thể dùng được và bản lưu nguyên vẹn. Kiểm đường tạo nháp dùng chung bộ viết cảnh và giữ các kỳ vọng cũ.
- Chạy pytest, các cổng frontend và kiểm toàn diff. Nếu có Ollama cục bộ và model đã khóa, dùng dữ liệu H02/H01 hư cấu đã lưu trong thư mục tạm để xác minh hành vi. Ghi rõ kết quả phát lại và kết quả gọi model.

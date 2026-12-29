# #356 · Kiểm nhận xét chưa chắc chắn về câu kết

PR 1 · `fix/validate-uncertain-cut-feedback` → `dev` · nền `9f52efded4613f81dd5b635f2d2c4ea429ce94e4` · Refs #356 · Refs #353. Dự kiến 60–130 dòng.

Phản hồi lưu ngày 29/12 cho thấy Critic đòi nhắc lại lệnh cắt dù bản đầy đủ kết đúng câu khóa. Áp dụng kiểm chứng hiện có cho nhận xét uncertain. Giữ câu hỏi hợp lệ về chi tiết khác, tình huống có hành động sau câu khóa và trích đoạn thiếu ngữ cảnh. Không gán nhãn thay model, không thêm lượt gọi.

Trên SQLite tạm và tắt dotenv, chạy `python -m pytest -q tests/test_check_story_review_claims.py`. Chứng minh nhận xét sai lọt trên nền, sau sửa bị từ chối. Phát lại dữ liệu đã lưu, kiểm BK-07, backend và frontend. Nếu mất nhận xét đúng, dừng và hoàn tác riêng thay đổi, kiểm lại nguồn và nháp cũ. Chờ nghiệm thu mới trước khi đóng issue. Không chạy staging hoặc bật billing.

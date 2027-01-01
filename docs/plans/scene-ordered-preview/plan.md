# Giữ thứ tự hành động và thoại giữa bản xem trước và luồng Writer

S2 sau khi S1, #983 và #984 đã squash vào dev. Nhánh feat/scene-ordered-preview, nền dev 44709ad0cec777279bbd6ae4d751cfb1b79208ed.
Refs #979

Áp dụng cho Ollama qwen2.5:7b khi đủ dữ kiện. Tôn trọng sửa đổi của tác giả và giới hạn ngữ cảnh. Kiểm cùng kết quả ở hai đường sinh.
Dự toán 470 dòng cả tài liệu, tối đa 499. Chạy test mới trên nền rồi chạy lại sau thay đổi.
    python -m pytest -q backend/tests/test_scene_block_plan.py backend/tests/test_scene_names_and_cuts.py
Kỳ vọng ban đầu — Writer chưa lập thứ tự khối. Sau thay đổi toàn bộ ca phải qua.
Kiểm thêm hồi quy liên quan trên SQLite hoặc Chrome cách ly. Không dùng dữ liệu thật, không gọi AI.
Dừng nếu mất nội dung, đổi sai thứ tự hoặc phát sinh ghi ngoài dự kiến. Khi cần, hoàn tác theo thứ tự ngược phụ thuộc bằng PR và chạy lại hồi quy trên nền trước đó.
Đối chiếu nền đỏ 7e88883dee57b4c9d26b98c80b87f8a28c3ca754 với nền sau T1. Không đổi backend hay domains. Chạy lại hồi quy trên nền mới.

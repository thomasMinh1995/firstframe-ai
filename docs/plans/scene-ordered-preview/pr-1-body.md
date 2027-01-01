## Giữ thứ tự hành động và thoại giữa bản xem trước và luồng Writer

Refs #979

Áp dụng cho Ollama qwen2.5:7b khi đủ dữ kiện. Tôn trọng sửa đổi của tác giả và giới hạn ngữ cảnh. Kiểm cùng kết quả ở hai đường sinh.
Phần S2 sau S1, #983 và #984. Nhánh feat/scene-ordered-preview vào dev từ 44709ad0cec777279bbd6ae4d751cfb1b79208ed.
Giữ issue mở để nghiệm thu riêng. Chưa đo mô hình thật hoặc triển khai.
Nếu sai nội dung hoặc ảnh hưởng bản thảo, hoàn tác phần phụ thuộc trước và kiểm lại dữ liệu.

## Kiểm thử
Lệnh chính — python -m pytest -q backend/tests/test_scene_block_plan.py backend/tests/test_scene_names_and_cuts.py
___

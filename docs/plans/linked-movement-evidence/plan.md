# Kiểm chuyển động qua các thao tác liên tiếp

Refs #725

Một PR `fix/verify-linked-movement-evidence` vào dev từ e5943ac779d9fc96d3b6d5fbf75a106a343ad136, dự toán 290–470 dòng.
Đọc Observation cho lần thử và thao tác nhấc rồi đặt. Giữ thứ tự, trạng thái, người, vật và đích.
Phân biệt bối cảnh với trở ngại tác động đến lần thử. Chuyển tham chiếu chưa chắc sang lượt
outline_cut_review có sẵn, buộc bằng chứng đúng nguồn, kiểm lại sau làm rõ. Lỗi chắc chắn chặn trước.
Không thêm regex, lượt gọi hay thay model. Tách checkpoint cũ. Dùng ví dụ giả.

- Trên nền và sau sửa chạy python -m pytest -q tests/test_linked_motion.py. Tái hiện chặn nhầm,
  kiểm phản chứng và kiểm cả luồng sửa. Chạy pytest, Ruff, các kiểm tra frontend và mobile 320/390.
- QA độc lập phát lại v1 #813, #827, #852. Dừng dùng phản hồi khi khác bước hoặc bất kỳ
  dấu băm input/prompt/schema. #704 nhận 12/12, bác 32/32. Không thêm lọt, tách chưa rõ.
  Kiểm B 2/2, giữ dữ liệu kín ngoài repo. Không lấy điểm dàn bị loại làm điểm Writer hay PDF.
- Sau review, CI và squash, kiểm dev, Staging HTTPS, ảnh và cấu hình. Một lô 4+2 v1,
  Gemini Developer Flash Lite, billing tắt, dự phòng 96 lượt (6 × 16), dự kiến 150–300 nghìn token.
  Đối soát Langfuse, lượt thử lại và quota. Chỉ nghiệm thu khi 6/6 liền mạch đến PDF,
  B 2/2 trên bản được áp dụng, Writer và PDF. Không chạy bù hay đóng issue tự động.

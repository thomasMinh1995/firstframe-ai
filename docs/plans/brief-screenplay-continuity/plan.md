# Giữ điểm dừng và thời lượng từ brief đến PDF

Base ban đầu là `origin/dev` tại `8b019811cb8d800a737baad4c8b4bd5f1be188fe`.
Đánh giá lại sáu brief Golden v1 trên SHA dev cuối. Mốc cũ là 3/6 PDF và 1/13 điểm dừng đạt. Giữ hai ca kiểm cuối ngoài Git.

| PR | Loại và nhánh | Issue | Dự toán thêm + xóa | Phụ thuộc |
| --- | --- | --- | ---: | --- |
| 1 | Fix · `fix/outline-cut-handoff` | #297 | 380 | dev gốc |
| 2 | Fix · `fix/writer-scene-context` | #323 | 240 | Dev gốc, code độc lập với PR 1 |
| 3 | Feature · `feat/brief-screenplay-duration` | #324 | 440 | Sau PR 1 và 2 |

1. Kiểm Story Plan với giới hạn số cảnh đã chốt. Dàn cảnh sinh theo mốc của từng cảnh và xác minh trước Writer. Giữ hở những gì brief để mở. RED/GREEN dùng test handoff cho sai số cảnh, sai chủ thể hoặc vượt điểm dừng và đề xuất có thể sửa trước khi bàn giao.
2. Giữ nguồn bắt buộc, bỏ dữ liệu lặp khỏi yêu cầu Writer của cảnh đích khi vượt ngân sách. Đo yêu cầu trước khi gửi, giữ thông báo 422 khi phần nguồn bắt buộc vẫn quá lớn. RED/GREEN dùng ca ba cảnh có dữ liệu nguồn lặp.
3. Giữ thời lượng mục tiêu trong nguồn bản đã chọn. Phân bổ cho Writer và hiện trên PDF. RED/GREEN dùng mốc 120 và 180 giây, khoảng 120–180 giây và bản lịch sử.
4. Chạy lại 6 brief gốc, dàn cảnh sinh mới. Lưu lần đầu và lý do mọi lần sinh lại. Đọc trace Story Plan trên Langfuse, đối chiếu các bước khác bằng Dataset và snapshot. Kiểm 13 điểm dừng, mở–thân–kết, chuyển biến quan hệ, thoại/khoảng lặng, câu kết/nhịp và thời gian đọc diễn thử. So PDF với bản đã chọn.

Kiểm bằng SQLite tạm, dotenv tắt, pytest, chuỗi kiểm frontend và browser mobile 320/390 px. Mỗi PR tối đa 499 dòng, tự review và đợi CI đúng SHA. Squash PR trước khi tạo nhánh phụ thuộc.

## PR 1

RED trên dev gốc với `PYTHON_DOTENV_DISABLED=1 AUTH_MODE=local python -m pytest -q tests/test_outline_cut_handoff.py`.
Bốn lượt tạo Writer trả 200 khi cần từ chối, lượt sinh lại không có phản hồi về mốc, và Story Plan giữ ghi chú một cảnh. GREEN yêu cầu chặn trước Writer, sinh lại theo góp ý và giữ đúng số cảnh trong ghi chú.

Pilot Chiếc khóa kéo tại head c81b422 xác nhận 422 trước Writer khi hai lần sinh đều bỏ câu kết. Cập nhật PR để ghép nguyên văn câu đã khóa từ brief sau phần hành động, kiểm tên người nói trong cảnh. Hồi quy bổ sung đỏ rồi xanh.
Pilot tiếp theo xác nhận nội dung câu khóa đã được gắn từ brief. Checker AI từng gán nhầm yêu cầu của cảnh cuối vào cảnh một và báo hành động sau điểm cắt dù không có trong diễn tiến. Chỉ dùng góp ý có trích yêu cầu đúng cảnh và trích đoạn đối chiếu có thật.

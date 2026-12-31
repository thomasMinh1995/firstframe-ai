Refs #725
Refs #356
Refs #353

## Kiểm hành động và nguồn trước khi công bố

Nhánh `fix/outline-and-critic-evidence` vào dev từ `9af545cf3f6c0ceed5268a978b057b1083545f5b`. Chỉ kiểm ngoại tuyến. Không công bố dữ liệu bộ kín, không tự chạy staging.

## Phát lại trước và sau sửa

- Ca 04 trên 07c3cb24 và ca 05–06 trên 9af545cf dùng cùng mã backend. Kiểm riêng phản hồi gốc và dữ liệu chuẩn hóa. Trên nền, cả hai lượt sinh dàn cảnh của mỗi ca khớp khóa yêu cầu, cả ba ca bị từ chối. Critic báo `invalid_card` ở 04 và 06.
- #725 nhận diện lời phân công có người nghe, hai phía riêng và thời điểm nhấc chung. Nhận diện lời xin phép được nói trực tiếp và thao tác kéo bằng chân ghế có hướng. Bản nháp cũ vẫn đọc được, không tự nối lượt chạy từ chính sách trước. Không thay prompt, hạn mức hay số lần thử.
- Ca 04 hết báo thiếu lời đáp. Vẫn phải sửa chỉ dẫn dừng lẫn vào hành động và chứng minh trạng thái vật trước khi buông tay. Dừng phát lại lúc yêu cầu sửa thay đổi.
- Ca 05 nhận ra lời xin phép ở bản thứ hai, vẫn chặn phản hồi đồng ý sai thời điểm. Bản đầu thiếu lời yêu cầu. Không suy diễn một cử chỉ mơ hồ thành tín hiệu kết thúc.
- Ca 06 qua kiểm cục bộ ở đề xuất đầu, dừng khi cần `outline_cut_review` chưa có phản hồi lưu. Kiểm độc lập bản thứ hai vẫn chặn lỗi ký tự.
- #356 chỉ hiển thị vị trí đã đối chiếu với câu trích. Ca 04 giữ trạng thái chưa chắc chắn, không phát hành chỉ dẫn bắt buộc. Ca 06 có mã thẻ hợp lệ nhưng trỏ sai nội dung. Khôi phục trên bản hiển thị khi một câu hoàn chỉnh chỉ khớp đúng một nguồn trong mạch truyện, có ràng buộc và lý do cùng xác nhận. Không đổi bản ghi, không chuyển đích sửa của tác giả. Bốn lỗi cũ của ca 02 đều qua với 2, 2, 3, 2 nguồn trên hai dạng phản hồi.

## Kiểm thử

- SQLite tạm, tắt dotenv, pytest chặn mạng. `python -m pytest -q tests/test_outline_and_critic_evidence.py` có 9 trượt, 31 đạt trên nền và 40/40 đạt sau sửa.
- `python -m pytest -q -n 3 --dist=worksteal --tb=short` đạt 11.633, bỏ qua 1, có 7 cảnh báo Pydantic. Sau khi bổ sung đối chứng và chuẩn hóa cờ regex, chạy lại 11 tệp liên quan, đạt 2.002/2.002. Hai lượt kiểm có phần giao nhau.
- Frontend qua typecheck, lint, 62 bộ kiểm thử, build. Mobile trên localhost đạt 62/62 ở 320 và 390 px. Ruff còn 96 phát hiện trên nhóm tệp backend, cùng số lượng và nhóm lỗi theo từng tệp như nền. Tệp kiểm thử mới sạch.
- Đây là kiểm tra ngoại tuyến. Chưa xác nhận dàn cảnh mới, Writer hay PDF trên staging. Giữ các issue mở và chờ chỉ định riêng trước khi nghiệm thu.

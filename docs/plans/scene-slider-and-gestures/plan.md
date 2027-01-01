# Giữ đúng vật khi kéo thử và giảm cử chỉ đệm

**Tích hợp #1003 · `4323b273`** · [Staging](https://github.com/thomasMinh1995/firstframe-ai/actions/runs/53120806677) đạt. Đối chiếu [`36/2/5` và Writer v55](../verify-story-to-pdf-p0/next-p0.md#g0-repair-1003) ở mốc này. Với bản mới, kiểm [v6 và v7 theo SHA](../verify-story-to-pdf-p0/next-p0.md#g0-versions). Giữ #979 mở chờ chấm đầu ra thực tế.

Refs #979

Nhánh fix/scene-slider-and-gestures vào dev từ 921ad017add1793cb941f7d2d01fe8f55622397e, sau #995. Dự toán 260 dòng.
Ca 01 ở bb5d6293 dùng va-li làm tân ngữ của thao tác thử khóa. Writer xếp nhiều cử chỉ trước một động tác và lặp nghiêng đầu.
Chỉ kiểm vật khi tác giả đã gắn lần thử khóa chung vào cảnh hai. Cho phép giữ quai hỗ trợ. Không thay hành động đã duyệt, không thêm lần sửa.
Giảm động tác phụ dồn dập của người diễn một mình. Giữ người, đích nhìn và hành động có chủ đích. Nháp khác chính sách phải đọc được và không tự nối.
Chạy python -m pytest -q backend/tests/test_scene_joint_and_padding.py trên nền rồi trên bản sửa. Trước sửa dự kiến lọt sai vật và lặp động tác. Sau sửa kiểm cả ngoại lệ.
Kiểm hồi quy dàn cảnh, thời lượng, lời khóa, nháp, streaming và frontend. Dừng nếu làm mất hành động hoặc tăng số lượt. Khi cần hoàn tác PR, kiểm lại bản lưu và không ghép lô khác cấu hình.
G0 riêng trên staging sau triển khai, 6 ca v1 và v1.1, 96 lượt miễn phí, tối đa 16 mỗi ca. Dừng theo mục 4 của next-p0 khi 503 lặp lại. Không bật cờ thử nghiệm.

# Nguồn hành động, căn cứ góp ý và nhịp diễn

**#1012 · `3c1f4759`** · Chính sách `36/2/6`, Writer v56. [Kết quả triển khai và kiểm thử](../feature-film-screenwriting/acceptance.md#g0-after-1010). Giữ mốc này khi [kiểm nháp hai chiều](../verify-story-to-pdf-p0/next-p0.md#g0-versions).

Refs #979

Một PR fix/scene-evidence-and-rhythm vào dev từ 67ae4417cbb9c5d1ca09bd0d4e4d29f5c71522e4. Dự kiến 340 dòng.
Tách lời xác nhận khỏi cử chỉ, trạng thái vật khỏi thao tác và nhận diện tín hiệu chủ ý. Sửa thứ tự bằng cách thay chuỗi sai, không ghép thêm vào mốc đã hoàn tất.
Chỉ diễn giải mã thẻ khi có căn cứ. Giữ nguyên phản hồi gốc, không tự duyệt. Giảm động tác đệm và nhìn lặp, giữ hành động tác giả.
Chạy python -m pytest -q backend/tests/test_scene_evidence_rhythm.py trước và sau. Dùng ví dụ độc lập. Kiểm âm tính về chủ thể, thứ tự, phủ định và trích dẫn. Kiểm lại nháp, Writer, Critic, mobile, frontend. Nếu sai nguồn hoặc phát sinh lượt mới, dừng và hoàn tác qua PR.
Sau squash, kiểm lại SHA staging, chạy G0 v1 và v1.1 theo next-p0 mục 4. Sáu ca một lần, 16 lượt mỗi ca, tối đa 96 lượt miễn phí. Dừng khi dịch vụ lỗi lặp. Giữ mở nếu thiếu bằng chứng.

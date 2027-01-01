Refs #353
Refs #356
Refs #969
Refs #803

## Bàn giao hai ca Critic và điều kiện chuyển chính sách

- #971 bổ sung kiểm xưng hô khi im lặng, nhầm người nói và ngoại lệ bắt buộc nói. Giữ #969 mở chờ đánh giá độc lập.
- #972 cập nhật mục 17. Chấm riêng nguồn, nghĩa, nhãn và hiển thị. Đối chiếu đoạn kế tiếp trước khi kết luận thiếu hành động. Giữ điểm dừng dàn cảnh của ca 06.
- Mốc #972 giữ 36/2/2. Chỉ dùng 36/2/3 khi #975 đã merge, triển khai và xác minh. Tách lô, giữ nháp cũ đọc được và chặn nối khác cấu hình.

## Kiểm tra

Nhánh `docs/muc-g0-critic-policy` vào `dev`, nền `49aaf0219672da606e6a281d5c6e82010f31b780`. Dự kiến dưới 180 dòng. Chỉ Markdown. RED/GREEN không áp dụng.

Đối chiếu kết quả từng SHA, dữ liệu lịch sử, bảng và liên kết. Kiểm `git diff --check origin/dev...HEAD` và `git diff --numstat origin/dev...HEAD`. Không gọi model, đổi cờ hay chạy lô staging. G0, G1 chưa đạt. G2 và pilot chưa mở.

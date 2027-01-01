Refs #353
Refs #801

## Xác minh hai cờ backend trước và sau lô G0

- Ghi cách đối chiếu từng backend, SHA, image, thời điểm khởi động và hai cờ. Phân biệt cờ tắt với trường vắng trong API.
- Giữ chính sách 33 ở mốc cũ. Lô mới dùng chính sách 36/2/2. Nếu cấu hình khác hoặc chưa xác minh được thì dừng.
- Giữ G0 và G1 chưa đạt, G2 và pilot chưa mở. Chưa đo trên staging, không đổi cờ hoặc gọi model.

## Kiểm tra

Nhánh `docs/muc-g0-runtime-flags` vào `dev`, nền `31b5cb0ec16e1ffe01a7a1ecbe96b4a2a41ced75`. Dự kiến dưới 140 dòng. Chỉ Markdown. RED/GREEN không áp dụng.

- Đối chiếu cách backend đọc cờ và loại trường khỏi API. Thử phần phân loại trong shell cục bộ với môi trường giả, kiểm cả biến thiếu, giá trị khác chuẩn và hai cờ trái nhau.
- Kiểm liên kết, điểm neo, bảng, số liệu lịch sử, `git diff --check origin/dev...HEAD` và `git diff --numstat origin/dev...HEAD`.

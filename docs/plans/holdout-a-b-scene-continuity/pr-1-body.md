## Thay đổi

- Giữ diễn tiến đã khóa theo cảnh trong Story Plan trước checkpoint và critic. Dàn cảnh dùng yêu cầu đúng cảnh để sửa phần thiếu hoặc vượt mốc.
- Kiểm mốc bị diễn lại và chỉ dẫn lẫn trong hành động trước Writer. Chỉ thu ngắn đề xuất AI khi tìm được lần diễn ra đầu với dẫn chứng gắn đúng câu và mốc. Writer giữ các hành động đã duyệt, đưa diễn xuất và thoại vào trước điểm cắt.

## Đỏ và xanh

Trên `12e29e4`, Story Plan nhận kết trái brief và endpoint Writer nhận 200 khi còn nhịp chạm lặp hoặc chỉ dẫn. Các hồi quy chuyển xanh. Kiểm cả cách diễn đạt lại lần đầu phát âm và lần đặt đạo cụ đúng chỗ trước câu chạm. Qua 98 kiểm thử liên quan.

## Kiểm tra

Chạy pytest backend. `pnpm typecheck && pnpm lint && pnpm test && pnpm build && git diff --check`. Browser 320/390 px đạt 48/48 qua SQLite tạm. A/B chạy từ brief gốc đến PDF, đối chiếu checkpoint Langfuse và Dataset. Bằng chứng ca kiểm cuối nằm ngoài Git. Điều kiện squash là 5/5 mốc theo metric v1 và toàn bộ CI xanh.

## Phạm vi diff

497 dòng thêm và xóa, gồm code, kiểm thử và plan.

Closes #330

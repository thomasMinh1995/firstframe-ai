# Streaming UI 25 · Kiểm tra phát hành và quay lui
P1 · `fix/streaming-rollout-checks` → `dev` tại `fe674e5586e4d1ef00302b12965b21e22d81a5bd`. Sau PR 17–20 và 24. Dự kiến 375 dòng.
Closes #818

Dùng Vải đầu mùa và SI-03, SQLite tạm, chặn mạng ngoài và thay model bằng fixture. Kiểm tra phát hành trong docs/testing. Không sửa giao diện hay bật cờ dịch vụ. Chưa đánh giá chất lượng model.
- Chạy `node tests/streaming-rollout.browser.cjs` với từng lỗi giả dồn gói và gọi lặp. Phải thất bại vì chưa thấy khối trước khi mở khóa hoặc số lần gọi khác một. Bỏ lỗi và chạy lại cùng kỳ vọng. Không thay kịch bản, bản chọn PDF hoặc nhận nhầm yêu cầu.
- Tắt preview, events nháp, khôi phục và v2 khi worker đang chạy trong `python -m pytest -q tests/test_streaming_rollout.py`. Đối chiếu GET, v1, checkpoint, kết quả và số lần gọi. Giữ cờ tắt để quay lui.
- Đo Chrome cùng máy, tối thiểu 30 mẫu mỗi cấu hình sau làm nóng. P95 TTFE và tổng không tăng quá 10%, đọc sớm nhanh hơn ít nhất 20%, lưu tới đọc nháp ≤ 1 giây, phản hồi dừng ≤ 100 ms và xác nhận p95 ≤ 1 giây từ khi có thể dừng. Phục hồi đúng 100% ca xác định. Mục chưa đạt hoặc thiếu chứng cứ giữ tắt.
- Kiểm pytest đầy đủ, frontend typecheck/lint/test/build, mobile, SI cả hai đường, từng provider giả, Caddy, diff, review và CI. Báo riêng điều kiện của từng provider.

# PR 8 · Đưa nút Dừng vào Trợ lý

P0 · `feat/assistant-stop-ui` → `dev` · Sau #718 · [Kế hoạch và lệnh kiểm](https://github.com/thomasMinh1995/firstframe-ai/blob/feat/assistant-stop-ui/docs/plans/streaming-ui/pr-8-plan.md)

Trợ lý hiển thị Dừng tạo hoặc Dừng góp ý khi v2 công bố khả năng `cancel` cho đúng lượt. Nút nằm ngoài vùng nhập bị khóa. Tác giả có thể xem cảnh khác trong khi chờ.

- [x] Thu gọn và mở lại giữ lượt đang chạy. Bấm đôi chỉ gửi một POST hủy. Đang dừng chuyển sang Đã dừng khi xác nhận được trạng thái và mục đã bỏ. Mất phản hồi cho phép kiểm tra bằng GET, không tự tạo lượt mới.
- [x] Gửi từ bếp rồi dừng trong khi xem mái hiên vẫn giữ Cảnh 2, kịch bản và lựa chọn PDF. Nếu lưu xong trước, có thể mở phương án. Phản hồi hủy đến muộn giữ nguyên bản sửa mới và con trỏ.
- [x] Kiểm cả hai công cụ bằng chuột và chỉ bằng bàn phím ở 320, 390 và 1280 px, tiếng Anh và tiếng Việt. Tab và Shift+Tab di chuyển đúng, tiêu điểm nhìn rõ, Enter kích hoạt và Esc thu gọn. Tạo lại có chủ đích dùng mã lượt mới.

Trên `73816282af`, `stream-control.cjs` và Chrome cùng báo thiếu Dừng góp ý. Sau sửa, đạt 50 bộ frontend, typecheck, lint, build, diff check, 16/16 ca SI-03 và 5 luồng đo. Mobile đạt 56/56 ca ở cả v1 và v2. Kiểm lại bản ghép với `16a1025ab8` sau #721, đạt 354 ca backend và 28/28 ca Chrome gồm 14 ca chỉ dùng bàn phím.

| Mốc đo ở Chrome 1280 px | Viết & sửa p50 / p95 (ms) | Góp ý p50 / p95 (ms) |
|---|---:|---:|
| Đến khung hình đang dừng | 6,45 / 14,6 | 9,4 / 15,5 |
| Thời gian giữ provider sau khi bấm | 21,15 / 74,9 | 23 / 136,1 |
| Từ khi nhả đến xác nhận | 11,5 / 21,8 | 12,1 / 28,6 |
| Từ khi bấm đến xác nhận | 32,15 / 95,8 | 33,9 / 182,7 |

Mỗi công cụ có 30 mẫu sau một lượt khởi động. 60/60 lượt dừng đã xác nhận, không thiếu mẫu. Mỗi lượt có một POST tạo và một POST hủy. Khung hình đang dừng chậm nhất 17,1 ms. Dùng SQLite tạm và provider giả. Với provider đồng bộ, ứng dụng có thể phải đợi lệnh đang chạy trả về. Chưa đo chi phí hay độ trễ model thật.

Mặc định giữ v1. Bật bằng `NEXT_PUBLIC_ASSISTANT_STREAM_V2=true` khi build. Để ẩn riêng nút, build với `NEXT_PUBLIC_ASSISTANT_STOP=false`. Có thể tắt khả năng dừng cho lượt mới ở server bằng `FIRSTFRAME_STREAM_CANCEL=false`. Server trả v1, v2 thiếu khả năng dừng và bản tắt nút đều đạt 12/12 ca, không có POST hủy. Tổng 446 dòng thêm và xóa.

Closes #716

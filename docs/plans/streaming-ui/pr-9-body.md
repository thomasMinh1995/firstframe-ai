# PR 9 · Dừng Làm rõ, Story plan và góp ý khung truyện

P0 · `feat/story-stream-stop` → `dev` · Sau #711 · [Kế hoạch và lệnh kiểm](https://github.com/thomasMinh1995/firstframe-ai/blob/feat/story-stream-stop/docs/plans/streaming-ui/pr-9-plan.md)

Bốn route analyze, clarify, plan và review nhận `request_id` qua query v2. Giao dịch lưu checkpoint cũng ghi mã generation để GET tìm lại đúng khung. Khi chưa có bản đang viết, v2 chỉ nhận khung đầu sau khi góp ý thành công và người gọi không chọn `proposal_only`. Bộ đọc xác minh bản đang viết vẫn nguyên ở checkpoint. V1 giữ hành vi cũ.

- [x] Dừng trước khi lưu giữ nguyên dự án. Dừng sau checkpoint giữ đề xuất đọc được, chặn critic chưa gọi hoặc bỏ phản hồi muộn. Bộ đệm đầy vẫn giữ checkpoint.
- [x] Chỉ đổi critic còn chờ của đúng generation thành `failed`, không gắn mã lỗi giả. Lệnh dừng lặp lại cho cùng kết quả. Giữ sửa đổi của tab khác và phân biệt worker hết hạn với dừng đã xác nhận.
- [x] Giữ câu trả lời, góp ý cũ và bản đang viết. Kiểm v1, v2, `proposal_only`, ngắt kết nối, tắt khả năng hủy, quyền truy cập, lỗi provider và lưu trước khi dừng.

Trên `9610f9e90e`, 12 ca HTTP mới đều đỏ, GET sau checkpoint trả 404. Bộ đọc cũ từ chối đề xuất v2 chưa áp dụng. Sau sửa đạt 18/18 ca trọng tâm và 374 ca backend liên quan. Ca hết hạn từng để critic chờ, đã kiểm lại sau sửa. Bản ghép với `4631aa31d2` sau #728 đạt 470 ca. Frontend đạt typecheck, lint, 50 bộ kiểm, build và diff check. Sau khi chuyển tiếp tham số mới qua bộ ghi thời gian thử nghiệm, đạt 16/16 ca SI-03, 5 luồng đo và 56/56 ca mobile.

Nối bộ đọc TypeScript với FastAPI trên loopback, kiểm 16 tổ hợp và 32 lần đua giữa lưu và hủy. 16 lượt lưu thắng, 16 lượt dừng thắng. GET và dữ liệu đã lưu luôn khớp, mỗi lượt gọi planner và critic đúng một lần trong nhóm đã đến bước góp ý. SQLite tạm và provider giả. Chưa gọi model thật.

Tắt `FIRSTFRAME_STREAM_CANCEL` bằng `false` để ngừng cấp quyền hủy cho lượt mới. Đặt `FIRSTFRAME_STORY_STREAM_V2=false` để nhóm này trở về v1. GET vẫn đọc được các lượt đã đăng ký. Nút Dừng ở Workspace thuộc PR 11. Tổng 476 dòng thêm và xóa.

Closes #726

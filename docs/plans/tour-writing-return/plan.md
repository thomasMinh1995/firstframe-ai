Refs #64

## Đưa người viết về đúng cảnh và vị trí soạn sau tour hướng dẫn

**Sau #1015** · Giữ lần trượt vị trí cuộn và lần chạy lại 37/37 trên fixture mới. [Đối chiếu T3](../muc-adaptive-guidance/plan.md#g8-t3-scroll) trong lượt thoát tour, nhất là khi bỏ qua ở 390 px. Kiểm trên cùng SHA với hai hành trình còn lại.

Khi chờ lưu hoặc lỗi, hướng dẫn theo trạng thái thật. Khi thoát, giữ cảnh, con trỏ và bản đang viết. Dùng fixture Workspace, giữ màu hiện tại, kiểm Chrome 320/390/1440 px. Không đổi luồng tự viết hoặc khôi phục của #958, #963, #973, #976.

Nền `fix/tour-writing-return` → `dev` tại `49aaf0219672da606e6a281d5c6e82010f31b780`. Phần độc lập, dự toán 450 dòng thêm và xóa kể cả test và tài liệu.

Kiểm tra bằng `node tests/contextual-guide.cjs <thư mục JS đã biên dịch>` trong checkout riêng với fixture, SQLite tạm và AI tắt. Chạy cùng test trước và sau, kỳ vọng thất bại trên nền rồi đạt khi có thay đổi. Chạy thêm `pnpm typecheck && pnpm lint && pnpm test && pnpm build` trong frontend.
Dừng nếu thay đổi dữ liệu dự án hoặc sai nội dung. Khi cần, hoàn tác riêng commit này và kiểm tra lại luồng cũ trên fixture. Không đổi schema dữ liệu.

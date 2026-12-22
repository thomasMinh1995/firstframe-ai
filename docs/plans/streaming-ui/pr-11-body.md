# PR 11 · Thống nhất thao tác Dừng trong Workspace

P0 · `feat/workspace-stream-stop` → `dev` · Sau #724, #730 và #733 · [Kế hoạch và lệnh kiểm](https://github.com/thomasMinh1995/firstframe-ai/blob/feat/workspace-stream-stop/docs/plans/streaming-ui/pr-11-plan.md)

- [x] Thanh công cụ có một nút Dừng cho mỗi lượt có quyền hủy. Đã thử Làm rõ, tạo lại khung, góp ý, gợi ý cảnh và cả hai loại phác hình. Bản nháp giữ endpoint `/draft-runs/{id}/cancel` và quyền nhận theo trạng thái đã lưu.
- [x] Phân biệt đang dừng, đã dừng, đã hoàn tất và chưa rõ kết quả. Đối chiếu bằng GET khi cần. Giữ khung đã lưu, ý tưởng sửa từ tab khác và lời thoại đang tự lưu. Thu gọn, Esc và rời trang không gửi lệnh hủy.
- [x] Chrome với API, SQLite và provider giả đạt 9 ca Workspace, 6 ca server v1, 6 ca tắt hủy và 3 ca mất phản hồi hoặc sai mã. Kiểm riêng cả bảy luồng bằng Tab, Shift+Tab, Enter và Esc ở 320, 390 và 1280 px. Nút cao 44 px, tương phản chữ 8,48∶1 và viền 5,94∶1. Đã thử đổi sang tiếng Anh, giữ cuộn và trả focus về trạng thái lưu khi đóng thông báo.

Trên `4e4b630d87`, ca Làm rõ chờ nút Dừng quá 7 giây. Khi thử thêm, bản nháp thiếu nút ngoài vùng khóa, tự lưu báo 409 sau khi dừng ảnh, dòng đang đọc dịch 47,5 px khi góp ý hết hạn và đóng thông báo làm mất focus. Đã sửa và chạy lại. Chỉ bỏ qua lượt ảnh rỗng của chính yêu cầu đang dừng. Vẫn bắt xung đột với ảnh có tệp, mã khác và sửa đổi ở tab khác. Hai fixture v1 chỉ rõ phiên bản. Ca hai tab của SI-03 yêu cầu `failed` khi có meta v2 và `pending` trên v1 theo hợp đồng #730.
Đạt 138 ca backend, typecheck, lint, 50 bộ frontend, build, 16/16 ca SI-03, 5 luồng đo, 56/56 ca mobile và kiểm diff. Bản ghép với `fdb16b35b2` đạt 300 ca backend, điều hướng và focus bản đọc, sửa một câu thoại và 30 ca chọn phạm vi sửa. Sau #739, bản ghép với `c6704fea9d` đạt thêm một lượt kiểm 191 ca. Kiểm bằng bàn phím trên bảy luồng ghi nhận 0,9–4,3 ms từ khi kích hoạt đến lúc thấy trạng thái chờ.
Mặc định tắt. Build với `NEXT_PUBLIC_WORKSPACE_STREAM_V2=true` hoặc danh sách cách nhau bằng dấu phẩy gồm `clarify`, `plan`, `review`, `scene-suggestions`, `scene-sketches`, `screenplay-sketches`, `draft`. Bỏ từng loại để quay lui. Không gọi model thật. Tổng 498 dòng thêm và xóa.

Closes #735

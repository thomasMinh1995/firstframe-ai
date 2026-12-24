# PR 10 · Dừng đề xuất dàn cảnh và phác hình

P0 · `feat/outline-sketch-stop` → `dev` · Sau #711 · [Kế hoạch và lệnh kiểm](https://github.com/thomasMinh1995/firstframe-ai/blob/feat/outline-sketch-stop/docs/plans/streaming-ui/pr-10-plan.md)

Cho phép chọn v2 cho `scene-suggestions`, `scene-sketches` và `screenplay-sketches`. Đối chiếu dự án, người sở hữu, lượt, phiên bản nguồn, cảnh và kịch bản khi có. Ảnh được kiểm định rồi ghi vào tệp `.part` riêng. Giao dịch thắng mới được tạo liên kết cứng đến tên PNG chưa tồn tại, cập nhật đúng mục và chốt trạng thái.

- [x] Dừng trước khi sinh hoặc trong khi chờ chặn kết quả muộn, giải phóng đúng mục đang chờ và giữ nguyên dàn cảnh, kịch bản, ảnh đã chọn cùng thay đổi của tab khác.
- [x] Kiểm ảnh lỗi, lỗi công bố, rollback SQLite sau khi tạo liên kết, trùng mã ảnh và dọn tệp. Lưu trước trả `completed`. Khi xóa tệp tạm lỗi hai lần, ghi cảnh báo để kiểm lại, không xác nhận dừng sai.
- [x] Kiểm hai đích ảnh, hai dự án, quyền sở hữu, mã lặp, mất kết nối và tắt khả năng hủy. Bỏ phương án và Dừng lượt có trạng thái riêng.

Trên `9610f9e90e`, 10 ca đỏ vì chưa có lượt v2 hoặc đã ghi PNG trước bước lưu. Hai ca v1 xanh. Sau sửa đạt 20/20 ca trọng tâm, gồm cả hai ca từng đỏ khi lỗi xóa tệp lần đầu. Đã bổ sung ID lượt cho hai fixture kiểm điều khiển. Đạt 510/510 ca backend liên quan và 606/606 ca trên bản ghép với `4631aa31d2` sau #728. Frontend đạt typecheck, lint, 50 bộ kiểm, build và kiểm diff. Đạt 16/16 ca SI-03, 5 luồng đo và 56/56 ca mobile ở 320 và 390 px.

Bộ đọc TypeScript và FastAPI qua loopback đạt 42 tổ hợp cùng 36 lần đua lưu và hủy. Đã xác nhận 21 lượt dừng trước, 15 lượt lưu trước. Mỗi lượt gọi provider giả một lần. Kiểm riêng 12 ca gồm gửi trùng đồng thời, sửa từ tab khác, dừng trước meta, lỗi muộn, trùng mã ảnh và dọn lại tệp sau lỗi kéo dài. SQLite và ảnh tạm. Chưa gọi model thật.

Vẫn dùng v1 mặc định. Đặt `FIRSTFRAME_STREAM_CANCEL=false` để ngừng cấp khả năng hủy cho lượt mới hoặc `FIRSTFRAME_OUTLINE_STREAM_V2=false` để nhóm này về v1. Giữ GET và ảnh đã lưu. Nút Dừng trong Workspace thuộc PR 11. Tổng 494 dòng thêm và xóa.

Closes #727

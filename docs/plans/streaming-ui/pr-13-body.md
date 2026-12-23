# PR 13 · Tách khối hành động và thoại từ JSON đang nhận
P0 · `feat/screenplay-block-parser` → `dev` · Sau #741 · [Kế hoạch và lệnh kiểm](https://github.com/thomasMinh1995/firstframe-ai/blob/feat/screenplay-block-parser/docs/plans/streaming-ui/pr-13-plan.md)

- [x] Chỉ phát khối hành động và lời thoại đã đóng trong `scene.blocks` hoặc `replacements`. Đọc cả khi tiêu đề đứng sau danh sách. Thử mọi điểm cắt byte với tiếng Việt, emoji, dấu ngoặc, chuỗi thoát và xuống dòng.
- [x] Kiểm loại, người nói, ID trong phạm vi, nội dung nguồn và chỉ dẫn sửa thoại. Loại trường hay ID trùng, dữ liệu dở, quá cỡ và sai nguồn. Thu hồi phần tạm đúng một lần nếu có lỗi muộn hoặc khác kết quả chuẩn.
- [x] Thử tối đa 200 khối và 20 thay thế, giữ một phần tử dở và các đối tượng đã kiểm có giới hạn. Schema paced hoặc composed giữ đường gọi cũ. Không ghi khối tạm vào dự án, không tự gọi lại. Kết quả cuối vẫn qua bộ kiểm của Writer.

Trên `1f1fbc06d1`, `test_two_blocks_before_outer_close` gọi đường đồng bộ hiện có và nhận 0/2 khối khi giữ đuôi JSON. Thay bằng `request_blocks`, cùng provider giả và kỳ vọng nhận 2/2 trước khi nhả. Hai ca lỗi bên nhận từng lộ ngoại lệ lúc thu hồi. Đã sửa, giữ lỗi gốc khi hủy và kiểm lại 48 lượt qua cả hai thứ tự bọc dataset và trace.
Đạt 47 ca bộ đọc với độ bao phủ 93%, 286 ca backend liên quan và 6.004 ca toàn bộ với SQLite tạm. Bỏ qua một ca theo hợp đồng cũ và có 7 cảnh báo Pydantic. Ruff và mypy đạt. Chạy thêm 600 mẫu hợp lệ, 2.400 mẫu lỗi và 1.024 lần cắt sớm. Đối chiếu đúng 5.529 khối.
Đạt typecheck, lint, 50 bộ frontend, build, kiểm diff, 16/16 SI-03 và 5 luồng đo. Lượt mobile đầu mất kết nối GET khi đọc thời lượng ở 390 px. Chạy lại cùng bộ với fixture mới đạt 56/56.
Mặc định tắt. Đặt `FIRSTFRAME_STREAM_BLOCKS=true` cùng `FIRSTFRAME_STRUCTURED_STREAM=true` và gọi rõ với provider hỗ trợ. Tắt cờ đầu để quay lui. Chưa nối HTTP hoặc model thật. Tổng 499 dòng thêm và xóa.

Closes #746

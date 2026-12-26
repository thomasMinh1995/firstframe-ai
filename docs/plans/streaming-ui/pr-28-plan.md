# [Streaming UI 28] [P1] Kiểm chứng khôi phục, hủy và chống gọi trùng

Refs #823

Tiếp nối #820 sau #821. Nhánh dự kiến `feat/stream-recovery-evidence` vào `dev`.

## Tiêu chí nghiệm thu

- Phân biệt nối lại events với lấy kết quả đã lưu sau reload. Kiểm tra một POST tạo và một lượt Writer cho mỗi ca trên fixture, giữ nguyên nguồn, kể cả khi mất phản hồi.
- Theo dõi hủy đến biên transport của provider. Xác nhận không tự phát lại hoặc lưu kết quả muộn. Tách UI, server và trạng thái upstream, không suy luận dừng tính phí từ phản hồi hủy.
- Chỉ ghi dấu chẩn đoán đã lọc, không kèm mã dự án, yêu cầu hay nội dung. Đối soát với trace thực khi được cấp phép. Độc lập với tối ưu TTFE.

Giữ riêng bằng chứng fixture và staging. Không thay đổi production, hạn mức hoặc gọi dịch vụ trả phí ngoài quyền đã cấp.

Nền dự kiến `b99edb2dfe62fb366508733586d455e29eee87ea` sau #821. Kiểm lại origin/dev khi bắt đầu. PR 28 dự kiến 180 dòng, tối đa 499. PR 27 và 28 độc lập.

Dùng `node tests/stream-recovery.cjs <js>` và `node tests/stream-recovery.browser.cjs` với SI-03. Đỏ khi thiếu dấu phân biệt snapshot và events đã xác minh, xanh khi đúng nguồn và không phát lại POST. Dùng `python -m pytest -q tests/test_vertex_stream.py` giả lập transport đang chờ rồi hủy từ API. Xác minh đóng transport, kết quả và số lần gọi. Chạy hồi quy phục hồi, Dừng, frontend, mobile và diff.

## Kết quả cách ly

- Trên nền, ca snapshot đã hoàn tất trả kết quả nhưng thiếu dấu `recovery-snapshot`. Giao diện nay ghi dấu này cho trạng thái kết thúc lấy từ GET snapshot. `recovery-state` chỉ xuất hiện sau khi xác thực trạng thái đầu của GET events. Các dấu không chứa ID hoặc nội dung, vẫn phụ thuộc build staging, origin và `?streamQA=1`. Không ghi dấu thành công cho dữ liệu sai hoặc đã hết hạn.
- Chrome 159, Node 24, Python 3.14, SQLite tạm. Dùng `tests/streaming_acceptance_fixture.py` ở 8055, Next build local ở 3055 với các cờ v2, Dừng, preview, recovery. Chạy `node tests/stream-recovery.browser.cjs`. Hai ca Writer ở 1280 px cùng cắt phản hồi rồi reload. Sau lưu, một GET snapshot. Khi giữ Writer ở cảnh đầu, thêm đúng một GET events cho cùng lượt. Mỗi ca một POST tạo, một lời gọi Writer giả, một phương án đúng mã, mở bằng Enter, đóng bằng Escape, giữ nguyên kịch bản. Bốn ca Story plan ở 320, 390 và 1280 px vẫn đạt.
- Khi hủy qua API lúc transport Vertex giả đang chờ, HTTP body đã đóng đúng một lần trước khi ghi cancelled. Bỏ qua nội dung phản hồi hủy rồi kiểm lại qua snapshot và events. Không có kết quả áp dụng được. Bộ pytest liên quan đạt 140/140.
- Giữ #823 mở. Cần trace thật để đối chiếu xử lý tại dịch vụ. Không thể suy ra điểm ngừng tính phí từ việc đóng HTTP. Chưa gửi thêm yêu cầu thật.

# [Streaming UI 29] [P2] Tự cuộn, bàn phím và giao diện mobile khi đang tạo nháp

Refs #824

Tiếp nối #820 sau #821. Nhánh dự kiến `fix/stream-draft-follow-mobile` vào `dev`.

## Tiêu chí nghiệm thu

- Dùng Vải đầu mùa kiểm ở 320, 390 px và desktop trong lúc luồng đang chạy. Cuộn lên hoặc tạm dừng phải giữ vị trí khi khối mới tới, tiếp tục theo dõi đúng cảnh.
- Kiểm bàn phím, focus, giảm chuyển động, chuyển cảnh và không tràn ngang. Không tự gọi lại hay làm mất dữ liệu đang viết.
- Kiểm hồi quy bằng fixture rồi xác minh trên staging trong lượt nháp được duyệt riêng.

Giữ riêng bằng chứng fixture và staging. Không thay đổi production, hạn mức hoặc gọi dịch vụ trả phí ngoài quyền đã cấp.

Từ origin/dev `879947bcf84676b0a71557c7d9e73ef914004545` sau #826 và #828, vào `dev`. Độc lập với PR 30. Dự toán 160 dòng, tối đa 499.

Dùng `node tests/draft-live.browser.cjs` thêm ca tự cuộn và điều hướng bàn phím khi luồng chạy. Đỏ nếu nhảy vị trí hoặc mất focus, xanh khi giữ đúng cảnh và thao tác. Kiểm mobile và frontend.

## Kiểm trước khi sửa

- Chrome và SI-03 với cờ events, mẫu Vải đầu mùa theo README. Tiêu chí bàn phím cho 320, 390 và 1280 px, chế độ giảm chuyển động. Bật thẻ bằng Space, Tab tới Theo dõi cảnh đang chạy rồi nhả từng bước. Tiêu điểm phải còn ở ô chọn, cảnh hiện tại nằm dưới phần điều khiển.
- Page Up khi ô có tiêu điểm hoặc cuộn bánh xe lên phải tạm dừng. Thẻ đang xem lệch tối đa 3 px khi cảnh tiếp theo tới, theo tiêu chí PR 22. Space theo dõi lại đúng cảnh thứ hai, Space tạm dừng thủ công. Kiểm thao tác với trình đọc, chuyển cảnh, tổng lượt gửi, dữ liệu nguồn và bề ngang trang.
- Dùng điều khiển, màu và kiểu chữ sẵn có trong DESIGN.md. Không thêm chuỗi giao diện. Chạy SI-03, bộ mobile và chuỗi frontend đầy đủ. Không thay đổi giao thức, lưu nháp hay cờ triển khai.

## Kết quả cục bộ

Từ frontend chạy `node tests/draft-live.browser.cjs` theo SI-03 trong [hướng dẫn kiểm thử](../../testing/streaming-rollout.md), Chrome 159, Next production build 3055, API 8055, SQLite tạm, provider giả. Bật DRAFT_RUN_EVENTS ở cả hai phía và WORKSPACE_STREAM_V2 phía trình duyệt. Mẫu tùy chọn thay ý tưởng, tên, dàn cảnh và phần viết của fixture, giữ các bước phân tích mô phỏng.

- Đỏ trên nền ở kiểm tra tiêu điểm khi chuyển bước. Ô theo dõi bị gỡ trong khoảng chưa có bước hiện tại. Page Up trên ô có tiêu điểm cuộn trang nhưng không tạm dừng. Kiểm thêm sau sửa lần đầu cho thấy dòng cảnh dịch 5,59 px khi dừng thủ công. Cố định dòng ở cả lúc cuộn lên làm lệch thẻ 29 px ở 390 px. Chỉ giữ dòng đang thấy khi tắt theo dõi bằng ô chọn, bỏ neo khi dòng ra khỏi tầm nhìn. Cuộn tự do vẫn dùng vị trí đọc của trình duyệt.
- Xanh 8/8, gồm rời và quay lại, chuyển mục đọc, chờ bản cuối, fallback và ba ca mới. Dùng Tab, Enter, Space, Page Up trên 320 và 1280 px. 390 px dùng thêm bánh xe. Kiểm focus hiển thị, cảnh tiếp theo nằm dưới thanh trạng thái, giảm chuyển động, không tràn ngang và một POST tạo với hai lần Writer cho hai cảnh, giữ ý tưởng và kịch bản gốc.
- Độ lệch tuyệt đối khi cuộn lên rồi nhận cảnh mới lần lượt 0,047 / 0 / 0 px ở 320 / 390 / 1280 px. Tạm dừng thủ công lần lượt 0,406 / 0 / 0 px. Trình đọc cũ lệch tối đa 0,782 px.
- Chưa dùng Vertex. Lặp lại trên staging với một lượt nháp khi có ngân sách riêng trước khi kết luận nghiệm thu.

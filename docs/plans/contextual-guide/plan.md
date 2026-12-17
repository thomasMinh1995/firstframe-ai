# Bot hướng dẫn theo ngữ cảnh · giai đoạn 1

[Feature #511](https://github.com/thomasMinh1995/firstframe-ai/issues/511) · [PR 1](pr-1-body.md) · `feat/contextual-guide` → `dev` tại `2137c011a3d34b5fa6ebe3b03428677fab70dbff`. Một PR độc lập, dự kiến 400–490 dòng thêm và xóa, tối đa 499.

## Mục tiêu và trải nghiệm

- Dấu hỏi mở Trợ lý FirstFrame ngay tại bước đang làm. Người mới có thể xem tour 7 bước, thực hành, bỏ qua hoặc tiếp tục như trước. Tách tiến độ xem tour khỏi trạng thái sáng tác.
- Đặt hướng dẫn ngay dưới thanh đầu trang, cho phép vừa đọc vừa làm theo. Dùng nhãn, nút, focus, màu Indigo & Peach trong DESIGN.md, dữ liệu “Vải đầu mùa” từ `frontend/app/sampleProject.ts`. Màn hẹp xếp lại theo chiều dọc.
- Chưa có dự án thì chỉ cách tạo. Ở Chất liệu và Làm rõ, phân biệt ý tưởng trống, nguồn thay đổi, câu hỏi còn mở và trường hợp đã đủ thông tin. Ở Story plan phân biệt đề xuất và bản đang viết.
- Dàn cảnh và Viết & sửa chỉ đúng nguồn, cảnh còn thiếu hoặc chỗ bắt đầu viết. Đọc & xuất chỉ tới bản đọc và điều kiện chọn PDF. Khi đang xử lý thì chờ, khi lưu lỗi hoặc còn sửa thì ưu tiên đối chiếu và giữ nội dung. Sau thành công hướng dẫn cập nhật theo trạng thái mới.
- Câu hỏi nhanh và thao tác chỉ vị trí dùng quy tắc cục bộ. Tách ngữ cảnh tối thiểu → câu trả lời có kiểu → đích điều hướng cho phép. Giữ dữ liệu tác giả ngoài đầu vào của bộ quy tắc. Chatbot có thể đề xuất câu trả lời theo cùng hợp đồng. Agent cần lớp cấp quyền và xác nhận riêng trước khi ghi hay gọi mô hình.
- Loại trừ LLM, tự thực hiện tác vụ, backend và nghiệm thu với người thật.

## Thứ tự và kiểm chứng

1. RED trên bản build dev sạch với `node tests/contextual-guide.browser.cjs` dùng Playwright và API giả. Khi đã có khung truyện mà chưa có cảnh, phím Enter trên ? đang mở Dự án mới thay vì trợ lý Dàn cảnh.
2. Tách quy tắc, nối trạng thái của workspace, thêm bảng hướng dẫn, focus và lối xem lại. GREEN khi cùng ca chỉ đúng nguồn, Escape trả focus, không tự lưu, không gọi AI. Giữ các kiểm tra tour hiện có qua lối xem lại.
3. Chạy `pnpm typecheck && pnpm lint && pnpm test && pnpm build && git diff --check`, các suite browser liên quan, bàn phím 320/390 px và desktop, đo tương phản, kiểm diff và theo dõi CI trên PR nháp. Checkout sạch không nạp dotenv, các ca tích hợp dùng SQLite tạm và provider giả.

## Kiến trúc và phạm vi mở rộng

- `guideFacts` chỉ lấy cờ, số lượng và vị trí còn thiếu. `ContextualGuide` bổ sung bước hiện tại và trạng thái chọn PDF của bản đang đọc. `GuideProvider` ánh xạ `GuideContext` sang `GuideReply`. Bộ quy tắc `suggestNext` chạy đồng bộ, tách khỏi React.
- Giao diện ánh xạ `GuideTarget` sang một danh sách điều khiển cố định. Chỉ mở vùng chứa, cuộn và đưa tiêu điểm tới đích. Nếu đích không sẵn sàng thì báo ngay tại trợ lý. Tour vẫn quản lý tiến độ của riêng nó.
- Khi thêm Chatbot, dùng bộ điều hợp bất đồng bộ có kiểm tra kiểu lúc chạy, bỏ kết quả trễ khi đổi dự án, bước hay phiên bản. Dùng quy tắc hiện tại khi dịch vụ lỗi. Tách đề nghị của Agent khỏi điều hướng, kiểm tra lại quyền, nguồn và xác nhận của người viết trước mỗi thao tác ghi.

## Kết quả cục bộ

- RED tại `2137c01` với Chrome, ca Dàn cảnh báo `false !== true` vì chưa có vùng Trợ lý FirstFrame. GREEN trên 1280/390/320 px với cùng kỳ vọng. Kiểm tra cả đổi dự án, giữ câu trả lời sau lỗi lưu và tiếp tục từ bước 6 khi chưa có cảnh.
- Tab, Enter, Space, Escape mở, chỉ ô nguồn và trả focus về dấu hỏi. Đo trên nền thực tế, chữ chính 15,08:1, nút chính 9,84:1, nút phụ 8,48:1 và viền focus 5,66–6,47:1. Mọi nút trợ lý trên mobile cao ít nhất 44 px.
- Đạt toàn bộ cổng frontend, 41 bộ kiểm thử, 8 lượt tour, các suite Bản đã lưu và đọc góp ý. Bảy tình huống chỉ vị trí trên dự án mẫu từ Story plan đến PDF không phát sinh ghi. Bộ mobile kịch bản đạt 52/52 trên SQLite tạm. Dùng viewport mô phỏng và provider giả.
- Khi review [#512](https://github.com/thomasMinh1995/firstframe-ai/pull/512), `node tests/resume-screenplay-scene.browser.cjs` thất bại trên `d8c0223` vì tiêu điểm dừng ở tiêu đề Viết & sửa. Sau khi sửa, kiểm thử đạt ở 320, 390 và 1440 px. Bot chỉ nút chọn cảnh, nút mở danh sách thu gọn hoặc ô soạn theo trạng thái, không tự chọn cảnh.

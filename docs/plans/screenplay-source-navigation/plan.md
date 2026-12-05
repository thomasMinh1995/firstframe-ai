# Feature — Quay lại đúng nguồn từ kịch bản và góp ý

- Nhánh `feat/screenplay-source-navigation`, base `dev`, baseline `9382ebeda3ac1ff442815066970e6e6647f909e5`.
- Một PR độc lập, dự toán 240–360 dòng thêm + xóa, gồm plan, test và mã. Thân PR dùng [pr-1-body.md](pr-1-body.md). Issue [#162](https://github.com/thomasMinh1995/firstframe-ai/issues/162).
- Phạm vi là điều hướng tới nguồn hiện hành đã xác minh và quay lại đúng cảnh kịch bản. Giữ cơ chế đọc snapshot cũ và đường tới khối kịch bản hiện có. Chi tiết về phần bị ảnh hưởng khi nguồn thay đổi thuộc task 2.

## Nghiệm thu

1. Từ cảnh đang viết, mở đúng cảnh và diễn tiến tương ứng trong Dàn cảnh.
2. Góp ý hiện hành có bằng chứng dẫn tới trường phù hợp của Chất liệu, câu trả lời Làm rõ, mục Story plan hoặc trường Dàn cảnh. Với mục nhiều thẻ, mở phần đầu của đúng mục vì nguồn góp ý trích theo mục. Đường tới đoạn kịch bản tiếp tục mở đúng khối.
3. Chỉ mở liên kết sửa khi ID, văn bản và ngữ cảnh cần thiết khớp nguồn hiện hành. Giữ đường đọc snapshot với góp ý lịch sử, câu trả lời đã giữ từ lượt cũ hoặc nguồn đã đổi.
4. Từ nguồn, nút **Về cảnh đang viết** đưa về đúng cảnh bắt đầu, giữ nội dung đang sửa. Điều hướng chỉ đổi giao diện và tiêu điểm. Các bước tự lưu hiện có tiếp tục xử lý khi tác giả thực sự sửa.

## Kiểm chứng

- Thêm một tình huống vào suite mobile hiện có, dùng SQLite tạm và provider giả của QA. Tại 320 và 390 px, kiểm mở đúng nguồn, tiêu điểm, trở lại cảnh, và số lượt ghi/gọi AI. Thêm ca nguồn đã đổi hoặc không xác minh được.
- RED trên SHA dev nêu trên. Chạy `pnpm test:browser:screenplay-mobile` với frontend QA ở 3034 và fixture API ở 8034. Ca mới phải đỏ ở chức năng mở đúng nguồn, các ca cũ giữ kỳ vọng.
- GREEN dùng cùng ca và cùng kỳ vọng. Sau đó chạy `pnpm typecheck && pnpm lint && pnpm test && pnpm build && git diff --check` trong `frontend/`, cùng browser suite và kiểm kích thước diff trên đúng head.

### Kết quả trên dữ liệu QA

- RED: `quay-lai-nguon` thất bại ở cả hai kích thước vì cảnh đang viết thiếu nút **Mở cảnh trong Dàn cảnh**. 14 ca cũ qua trên dev.
- GREEN: 16/16 ca qua. Ca mới kiểm tiêu điểm đúng cảnh, câu trả lời, mục Story plan và giới hạn tác giả. Quay về đúng cảnh 2 và đọc được nguồn cũ sau đổi giới hạn. Số lượt ghi giữ nguyên khi chỉ điều hướng.
- Typecheck, lint, 30 bộ test frontend, production build và `git diff --check` đều qua trong checkout cách ly.

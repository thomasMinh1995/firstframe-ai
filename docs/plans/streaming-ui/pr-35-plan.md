# Streaming UI 35 · Đồng bộ lượt tạo nháp giữa các tab cùng dự án

Refs #824

Nhánh `fix/stream-draft-tab-sync` vào `dev` từ `1858c59506c684ba9b977af7ef0137e39addb7b4`. Sau #836, độc lập với PR 34. Dự toán 300 dòng, tối đa 499. [Đối chứng staging](https://github.com/thomasMinh1995/firstframe-ai/issues/824#issuecomment-8109729316).

## Mục tiêu và nghiệm thu

- Khi tab khác tạo lượt cùng dự án, tải lại danh sách từ máy chủ, bỏ hành động tạo mới nếu có lượt chặn. Chỉ mở tự động khi chưa chọn nháp, bảo toàn phần đang đọc hoặc sửa. Khi không nhận được tín hiệu, kiểm lại lúc quay về. Bảo vệ trước hồi đáp cũ, khác dự án và lỗi tải.
- Đỏ nếu tab quan sát vẫn mời tạo mới. Xanh khi nhận đúng lượt mà không tải lại cả trang, cùng dự án chỉ một POST, không gửi lại do lỗi, không làm thay đổi dự án khác. Giữ cơ chế mở lượt chặn từ máy chủ.

## Cách kiểm

- Dùng Vải đầu mùa từ README và dữ liệu QA #824. Kiểm bằng Chrome ở 320 × 720, 390 × 900 và 1280 × 900. Dùng bàn phím, kiểm viền focus, không tràn ngang và chế độ giảm chuyển động.
- Chạy `node tests/draft-tab-sync.browser.cjs` với fixture SI-03, hai cờ sự kiện nháp bật trên localhost 3055/8055. Cách ly SQLite, tắt dotenv, provider giả, không dùng Vertex.
- Từ frontend chạy `pnpm typecheck && pnpm lint && pnpm test && pnpm build && git diff --check`, `pnpm test:browser:screenplay-mobile` trên fixture Workspace và các suite liên quan. Tự review và kiểm tra CI trên head cuối. Mở PR nháp, giữ #824 chờ kiểm thực tế sau merge.

## Kết quả cục bộ

- Trên bản đối chứng, sau khi tạo từ cửa sổ 320 px, tab 390 px đã mở không nhận bộ chọn trong 5 giây. Bản sửa chỉ gửi tín hiệu `refresh` qua kênh riêng của dự án. Mỗi tab tự đọc danh sách có kiểm tra từ máy chủ. Khi kênh bị chặn, tab kiểm tra khi trở lại.
- Chrome qua 4 ca đồng bộ trong một kịch bản 6 trang. Hai tab 390 và 1280 px nhận cùng lượt, bỏ nút tạo mới, nhận tiến độ sang bước đối chiếu kế hoạch. Một POST duy nhất, giữ nguyên nguồn và dự án khác. Giữ lượt cũ đang đọc đến khi người dùng mở lượt mới. Đã kiểm Tab, Enter, Space, viền tiêu điểm và tràn ngang.
- Lỗi 503 của truy vấn cũ không ghi đè dữ liệu mới. Khi truy vấn hiện tại lỗi, ẩn nút tạo mới và cho tải lại danh sách. Phiên bản hủy GET khi đổi dự án làm ca hướng dẫn không nhận được phản hồi cũ. Đã chuyển sang bỏ qua phản hồi hết hiệu lực và giữ nguyên kiểm thử.
- Sau khi chạy riêng với đúng cổng API fixture, `node tests/onboarding-seven-steps.browser.cjs` đạt 67/67, mobile 62/62, `node tests/draft-live.browser.cjs` đạt 8/8. Typecheck, lint, 53 bộ frontend, build và kiểm tra diff đạt. Cập nhật nền từ `6b27c35` qua #838 chỉ bổ sung tài liệu benchmark.
- Chưa nghiệm thu lại trên staging. Không phát sinh lượt Vertex.

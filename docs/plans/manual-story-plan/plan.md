# P0 · PR 02 · Tự viết khung truyện

[Issue #957](https://github.com/thomasMinh1995/firstframe-ai/issues/957) · `feat/manual-story-plan` → `dev` · nền `8e660065d70eb9d37ad8c6fd5741c5f831b08c86`.
Mở độc lập với [PR 01](https://github.com/thomasMinh1995/firstframe-ai/pull/954) vì API đã hỗ trợ lưu khung tự viết. PR 01 bổ sung kiểm thử API và vẫn được review riêng.
[Thân PR](pr-2-body.md) dùng Refs để theo dõi nghiệm thu toàn hành trình trong P0.
Nền kiểm tra cục bộ `bf83ade4ca072f6015dd57baf2e736adf1417471`. Dự toán 260–420 dòng bao gồm kiểm thử và tài liệu.

1. Từ Chất liệu có chữ, mở trình sửa tại Mở đầu. Mẫu ba phần chỉ nằm trong giao diện. Tên mặc định, tóm tắt và nội dung đều để trống. Cho phép đọc đề xuất bên cạnh và tiếp tục bản đã sửa.
2. Khi có chỉnh sửa, dùng hàng đợi ProjectAutosave hiện tại. Kiểm con trỏ, bộ gõ tiếng Việt, phản hồi lưu đến trễ và mở lại. Tránh dựng lại trình sửa ở ký tự đầu.
3. Cho dàn cảnh khi có chữ trong một phần. Đợi xác nhận lưu trước khi tạo từ bản hiện tại. Khi lưu lỗi, giữ chữ và cho thử lại. Mở đúng dàn cảnh đã có để đối chiếu. Giữ lựa chọn lịch sử và xác nhận riêng khi đổi thời lượng.
4. Dùng câu chuyện ở bến xe trong fixture hiện có. Chạy `node tests/first-story-plan-adoption.browser.cjs` với API QA, Chrome ở 320, 390 và 1440 px. Kiểm Tab, Enter, Escape và so sánh lượt gọi provider trước và sau khi tự viết.
5. Chạy `pnpm typecheck && pnpm lint && pnpm test && pnpm build && git diff --check` và `pnpm run test:browser:screenplay-mobile` với SQLite tạm.

Dừng nếu mất chữ, gọi AI ngoài lựa chọn hoặc tạo trùng dàn cảnh. Có thể hoàn tác riêng thay đổi frontend, sau đó mở lại dự án để đối chiếu khung và nguồn dàn cảnh qua API. Không thay schema hay dữ liệu đã lưu.

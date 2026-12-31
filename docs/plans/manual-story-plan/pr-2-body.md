# Cho phép tự viết khung truyện trong Workspace

Refs #957

PR này tách trực tiếp từ `dev` tại `8e660065d70eb9d37ad8c6fd5741c5f831b08c86`. PR #954 kiểm thử hợp đồng API riêng. Hai PR có thể review độc lập.

## Hành vi

- Mở mẫu ba phần từ Chất liệu hoặc tiếp tục bản đã lưu. Giữ đề xuất AI để tác giả tự chọn.
- Tự lưu từ lần sửa đầu. Chờ bản lưu mới nhất để mở dàn cảnh và giữ nguồn nếu đã có dàn cảnh.
- Dùng lại API, trình sửa, cơ chế lưu và đối chiếu hiện tại. Hướng dẫn toàn hành trình thuộc phần sau.

## Bằng chứng

- Trên `bf83ade4ca072f6015dd57baf2e736adf1417471`, Chrome chờ nút “Tự viết khung truyện” quá 9 giây ở ca checkManual.
- Nền mới chỉ cập nhật tài liệu. Mã frontend, backend và workflow CI giống nền thử.
- Chạy `node tests/first-story-plan-adoption.browser.cjs` với `backend/tests/ui_workspace_fixture.py`, dữ liệu mẫu và provider giả.
- Từ frontend, chạy `pnpm typecheck && pnpm lint && pnpm test && pnpm build && git diff --check` và `pnpm run test:browser:screenplay-mobile`.
- Đạt trên Chrome 159 với SQLite tạm ở 320, 390 và 1440 px. Tab từ ô ý tưởng tới nút viết ở 320 px. Enter mở khung, Escape đóng trường chưa thay đổi. Mô phỏng IME bằng Chrome DevTools Protocol, kiểm chữ “Đêm” và vị trí con trỏ.
- Mở lại sau tự lưu giữ nguyên nội dung. Tạo đúng một dàn cảnh từ bản đã lưu. Khi sửa khung sau đó, hiện đối chiếu và giữ nguyên dàn cảnh. Ở 390 px, chặn một lần lưu, kiểm còn chữ và chưa tạo dàn cảnh trước khi thử lại.
- Số lượt gọi provider văn bản, kịch bản, góp ý và ảnh giữ nguyên trong luồng tự viết. Đề xuất AI chưa nhận vẫn đọc được bên cạnh mẫu trống.
- Typecheck, lint, 63 bộ kiểm thử frontend, build production và kiểm tra diff đều đạt. Bộ hồi quy kịch bản mobile đạt 62/62 ở 320 và 390 px.

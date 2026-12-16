## Viết & sửa theo cảnh

Closes #491

Đặt danh sách cảnh, trang viết và trợ lý cạnh nhau trên desktop. Màn hẹp mở công cụ khi cần. Thêm Tập trung, chuyển cảnh, số từ, thao tác đoạn và liên kết từ trích dẫn đến góp ý. Xem phần sửa trong mạch cảnh trước khi xác nhận lưu. Giữ luồng lưu và hoàn tác hiện có, không thêm thư viện hay đổi API.

## Kiểm chứng

- `pnpm test:browser:screenplay-mobile` tại `31cc0a2` đạt 48/52, thiếu Tập trung và Xem trong mạch cảnh. Sau sửa đạt 52/52 trên Chrome ở 320×900 và 390×900, có giảm chuyển động.
- Tab, Enter và Esc ở 320, 390 và 1440 px. Tiêu điểm hiện rõ, trở lại đúng chỗ và giữ vị trí nhập. Đã kiểm chuyển cảnh khi chờ, quay lại, đổi nguồn, áp dụng và hoàn tác lời thoại.
- Checkout cách ly với `PYTHON_DOTENV_DISABLED=1`, SQLite tạm và AI mô phỏng. Đạt `pnpm typecheck && pnpm lint && pnpm test && pnpm build && git diff --check`, 40 bộ test frontend và 5 bộ kiểm trình duyệt về cảnh, nguồn, thứ tự thao tác, lời thoại và hình phác.
- `git diff --check origin/dev...HEAD` và `git diff --numstat origin/dev...HEAD` · 437 dòng thêm + xóa. [Kế hoạch và cách kiểm](https://github.com/thomasMinh1995/firstframe-ai/blob/feat/screenplay-writing-studio/docs/plans/screenplay-writing-studio/plan.md).

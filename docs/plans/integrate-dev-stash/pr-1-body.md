Closes #488

## Phạm vi
Tùy biến prompt theo từng service, giới hạn trace cục bộ và bổ sung chỉ mục SQLite theo chủ dự án. Tải JSONL qua phiên đăng nhập, mở nháp đã lưu, chuyển đến logline bằng bàn phím và giữ bản đọc khi lưu hoặc góp ý gặp lỗi. Giữ luồng xác thực và bố cục mới của dev.

## Kiểm chứng
- **RED** trên `605f435`. Năm ca pytest và ba bộ Node trượt. Chrome tái hiện mất bản xem trước sau lỗi lưu và thiếu lối tới logline.
- **GREEN** trên nền `3d7b71c`. Dùng Python 3.13, provider giả, SQLite tạm và bản xuất Git cách ly. `python -m pytest -q -rs` đạt 4.069 ca, bỏ qua một hợp đồng lịch sử. `pnpm typecheck && pnpm lint && pnpm test && pnpm build` đạt cả bốn bước với 40 bộ kiểm.
- Chrome đạt 16/16 ca streaming và 50/50 ca mobile ở 320 và 390 px. Kiểm thêm Tab, Enter và Space khi tải JSONL, gồm lỗi 403, ở 320, 390 và 1280 px.
- `git diff --check origin/dev...HEAD` đạt. Tổng cộng 28 tệp, 456 dòng thêm và 41 dòng xóa, tương ứng 497 dòng.

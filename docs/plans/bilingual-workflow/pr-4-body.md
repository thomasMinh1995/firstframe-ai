# Giữ đúng trạng thái tự lưu khi đổi tiếng

Closes #526

Giai đoạn 1 · [Công việc 04](giai-doan-1.md) · `fix/locale-safe-project-save` → `dev` · nền thực hiện `46aa24f0b51c9622b3464e41f099643c21d76eb5` · sau PR 02, 03 · dự toán 440 dòng.

Giữ loại lỗi, số liệu và hành động trong state. Bỏ kiểm tra tiền tố Thời lượng, dùng mã lỗi. Xử lý xác nhận lưu muộn, IME, xung đột và đọc lại sau khi mất phản hồi. Giữ lời nhắc khi rời trang. Phạm vi chính gồm projectsApi.ts, projectAutosave.ts, useProjectAutosave.ts, briefSeconds.ts, Workspace.tsx.

- Kiểm thử theo [quy ước](giai-doan-1.md) — F · autosave.cjs, B · ui-language.browser.cjs.
- **RED dự kiến** — Đổi sang EN sau lỗi thời lượng khiến thông báo còn tiếng Việt hoặc không xoá được khi sửa đúng.
- **GREEN cần đạt** — Lỗi đổi tiếng ngay, sửa hợp lệ mở lại tự lưu. Không tạo save_id, PUT, lịch sử, lần thử lại hay phản hồi thành công giả chỉ vì đổi giao diện.
- [x] RED `autosave.cjs` nhận undefined thay vì duration_range. GREEN kiểm đúng mã và khôi phục sau thay đổi thời lượng. Chrome kiểm đổi giao diện trong khi lưu, còn nguyên 421 đang nhập, đúng một PUT khi sửa thành 240, giữ nguyên tiêu đề và tiếng sáng tác.
- [x] Đã chạy `pnpm typecheck && pnpm lint && pnpm test && pnpm build && git diff --check` trong worktree cách ly, không nạp .env. Chrome kiểm tra bộ chọn bằng bàn phím ở 320, 390, 1440 px. Sau lỗi CI đã kiểm lại saved-library.browser.cjs ở bốn kích thước. Phản hồi 409 khi khôi phục có nhãn riêng kể cả với máy chủ cũ. Chrome đã qua screenplay-context.browser.cjs với SQLite tạm, gồm lỗi 503 và thử lại có thời gian chờ, giữ thao tác bàn phím trước khi xuất. Tổng +183 / −61. Xem SHA và kiểm tra CI tại PR.

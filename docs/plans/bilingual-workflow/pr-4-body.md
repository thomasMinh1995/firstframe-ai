# Giữ đúng trạng thái tự lưu khi đổi tiếng

Closes #___

Giai đoạn 1 · [Công việc 04](giai-doan-1.md) · `fix/locale-safe-project-save` → `dev` · nền thực hiện `___` · sau PR 02, 03 · dự toán 440 dòng.

Giữ loại lỗi, số liệu và hành động trong state. Bỏ kiểm tra tiền tố Thời lượng, dùng mã lỗi. Xử lý xác nhận lưu muộn, IME, xung đột và đọc lại sau khi mất phản hồi. Giữ lời nhắc khi rời trang. Phạm vi chính gồm projectsApi.ts, projectAutosave.ts, useProjectAutosave.ts, briefSeconds.ts, Workspace.tsx.

- Kiểm thử theo [quy ước](giai-doan-1.md) — F · autosave.cjs, B · ui-language.browser.cjs.
- **RED dự kiến** — Đổi sang EN sau lỗi thời lượng khiến thông báo còn tiếng Việt hoặc không xoá được khi sửa đúng.
- **GREEN cần đạt** — Lỗi đổi tiếng ngay, sửa hợp lệ mở lại tự lưu. Không tạo save_id, PUT, lịch sử, lần thử lại hay phản hồi thành công giả chỉ vì đổi giao diện.
- [ ] Bằng chứng `___` · [kiểm tra chung](plan.md) `___` · thực tế `+___ / −___`, tổng ≤ 499 · tự rà soát và xác nhận CI trên SHA `___`.

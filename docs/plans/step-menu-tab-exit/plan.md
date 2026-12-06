# Fix · Thu menu Đổi bước khi Tab ra ngoài

- Mục P3 của đợt rà Workspace sau PR #207. Theo dõi tại [issue #216](https://github.com/thomasMinh1995/firstframe-ai/issues/216).
- Nhánh `fix/step-menu-tab-exit` từ `origin/dev` tại `5bc2fa3fb276ab9890f7561aa16b2d8cc1e11f1b`. Một PR độc lập vào `dev`, dự kiến 65–115 dòng thêm và xóa, tối đa 499. Dùng [mẫu thân PR](pr-1-body.md).

## Phạm vi và nghiệm thu

1. Trên mobile, khi Tab hoặc Shift+Tab rời nút **Đổi bước** và danh sách của nó, thu menu. Giữ tiêu điểm trên điều khiển vừa tới và trong vùng nhìn thấy, kể cả khi đang cuộn sâu.
2. Tab giữa các mục trong menu vẫn đọc được đủ bước. Esc trong menu trả tiêu điểm về nút mở. Enter vẫn mở menu hoặc chọn bước như trước. Giữ bước đang đọc khi chỉ thu menu.
3. Giữ điều hướng desktop theo [DESIGN.md](../../../DESIGN.md). Việc thu menu không gửi yêu cầu lưu hoặc tạo nội dung.

## Trình tự và cách kiểm

1. Bổ sung Tab và Shift+Tab vào ca `doi-buoc-khi-cuon-sau` của `pnpm test:browser:screenplay-mobile`. Với build production, Chrome và SQLite tạm, xác nhận RED trên dev ở 320×900 và 390×900 vì menu vẫn mở sau khi tiêu điểm ra ngoài.
2. Thu menu khi tiêu điểm rời cụm điều hướng mobile. Để trình duyệt giữ tiêu điểm theo thứ tự Tab.
3. GREEN với cùng ca và toàn bộ suite mobile. Chạy suite context và `pnpm typecheck && pnpm lint && pnpm test && pnpm build && git diff --check`. Kiểm diff toàn PR rồi mở vào `dev`.

## Kết quả kiểm thử

- RED tại `5bc2fa3`. Ở 320×900 và 390×900, Tab tới Tùy chọn bản lưu và Shift+Tab tới bộ chọn dự án đều giữ đúng tiêu điểm, nhưng `aria-expanded` vẫn là `true` và danh sách vẫn hiện. Toàn suite qua 44/46 ca.
- GREEN với cùng kỳ vọng trên Chrome và SQLite tạm. Cả hai hướng Tab thu menu và giữ tiêu điểm nhìn thấy tại điều khiển vừa tới. Esc và Enter vẫn hoạt động khi cuộn sâu.
- Suite context, 46/46 ca browser mobile, typecheck, lint, 31 bộ test frontend, build production và kiểm tra diff đều qua.

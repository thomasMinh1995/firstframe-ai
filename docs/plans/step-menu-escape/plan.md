# Fix · Đóng menu Đổi bước bằng Esc

- Mục P3 của đợt rà soát Workspace. Theo dõi tại [issue #204](https://github.com/thomasMinh1995/firstframe-ai/issues/204).
- Nhánh `fix/step-menu-escape` từ `dev` tại `5b6122321e6b22bea5c095521738ee1bb7790b15`. Một PR độc lập, dự kiến 55–90 dòng thêm và xóa, tối đa 499. Dùng [mẫu thân PR](pr-1-body.md).

## Nghiệm thu

1. Khi menu mobile đang mở, nhấn **Esc** tại nút mở hoặc trong danh sách đóng menu và trả tiêu điểm về nút **Đổi bước** đang nhìn thấy, kể cả khi đã cuộn sâu.
2. Giữ tên bước đang xem. Người viết có thể mở lại bằng **Enter** và chọn một bước khác bằng bàn phím như hiện tại.
3. Giới hạn xử lý phím trong điều hướng mobile. Đóng và mở menu chỉ đổi giao diện, không gửi yêu cầu ghi hoặc tạo nội dung.

## Trình tự và cách kiểm

1. Bổ sung **Tab → Esc → Enter** vào ca `doi-buoc-khi-cuon-sau` trong `pnpm test:browser:screenplay-mobile`. Với Chrome, bản production và SQLite tạm, xác nhận RED ở 320×900 và 390×900 vì menu vẫn mở và tiêu điểm nằm trong danh sách.
2. Dùng trạng thái mở và ref của nút **Đổi bước** để đóng menu và trả tiêu điểm.
3. Chạy lại cùng ca với cùng kỳ vọng ở hai độ rộng, toàn bộ suite mobile và `pnpm typecheck && pnpm lint && pnpm test && pnpm build && git diff --check`. Kiểm diff trước khi mở PR vào `dev`.

## Kết quả kiểm thử

- RED tại `5b61223`. Ca `doi-buoc-khi-cuon-sau` thất bại ở cả 320 và 390 px. Esc để `aria-expanded` ở `true` và tiêu điểm còn trong danh sách.
- Baseline qua 44/46 ca. Hai lỗi đều thuộc phần Esc mới ở 320 và 390 px.
- GREEN với cùng suite trên Chrome, bản production và SQLite tạm. Cả 46/46 ca mobile qua. Khi cuộn sâu, Esc đóng menu từ nút mở hoặc từ danh sách, trả tiêu điểm nhìn thấy được, giữ bước hiện hành và vẫn mở lại được bằng Enter.
- Suite context, typecheck, lint, 31 bộ test frontend, build production và kiểm tra khoảng trắng trong diff đều qua.

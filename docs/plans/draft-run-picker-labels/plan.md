# Fix · Rút gọn nhãn chọn lượt tạo nháp

- Mục 6 của đợt rà soát Workspace. Issue [#194](https://github.com/thomasMinh1995/firstframe-ai/issues/194).
- Nhánh `fix/draft-run-picker-labels` từ `dev` tại `b996e93d0ab9605d5647e4626eddaf54d46e5e8b`. Một PR vào `dev`, dự kiến 95–170 dòng thêm và xóa, tối đa 499. Dùng [mẫu thân PR](pr-1-body.md).

## Phạm vi và nghiệm thu

1. Trong **Lượt tạo đã lưu**, nhãn chỉ gồm số lượt và trạng thái, ví dụ **Nháp 2 · Sẵn sàng**. Số lượt bắt đầu từ 1 theo thứ tự tạo của dự án, giữ nguyên khi đổi lượt, cập nhật trạng thái hoặc mở lại dự án. Hiện lượt mới nhất trước như hiện tại.
2. Đặt ngày giờ đầy đủ, gồm giây, ngay dưới ô chọn. Dòng này lấy từ đúng lượt đang xem và cho biết khi lượt cũ thiếu ngày giờ. Giữ ID dùng để tải nháp và việc lưu phần đang sửa trước khi đổi lượt.
3. Kiểm tra ở 320 px và 390 px với hai lượt cùng trạng thái **Sẵn sàng**. Đổi lượt và mở lại dự án, đo nhãn để xác nhận đủ chỗ và kiểm tra nội dung ngày giờ.

## Trình tự

1. Thêm ca `chon-luot-tao-nhap` vào `pnpm test:browser:screenplay-mobile` và chạy trên `dev` bằng fixture SQLite tạm. Kỳ vọng đỏ do nhãn còn ngày giờ, không phân biệt được số lượt.
2. Giữ thứ tự trả về của API theo lượt tạo. Rút gọn nhãn và gắn ngày giờ ngay dưới ô chọn.
3. Chạy lại ở 320 px và 390 px. Chạy `pnpm typecheck && pnpm lint && pnpm test && pnpm build && git diff --check`, kiểm diff toàn PR rồi mở vào `dev`.

## Kết quả kiểm thử

- RED trên `b996e93`. Ca `chon-luot-tao-nhap` lỗi ở cả hai độ rộng với hai lượt thật cùng trạng thái Sẵn sàng. Nhãn ghép ngày giờ cần khoảng 313 px, trong khi ô chọn chỉ còn 208 px ở màn 320 px và 278 px ở màn 390 px.
- GREEN với bản production, Chrome và fixture SQLite tạm. Bộ browser mobile qua 44/44 ca, 22 ca ở mỗi độ rộng. Ca mới xác nhận nhãn vừa ô chọn, hai lượt cùng trạng thái phân biệt được, ngày giờ có giây và khớp ID lượt khi đổi hoặc mở lại. Các thao tác xem lại không ghi dữ liệu.
- Ca chọn lượt cũng qua ở desktop 1440 px. Typecheck, lint, 31 bộ test frontend, build production và kiểm tra diff đều qua.

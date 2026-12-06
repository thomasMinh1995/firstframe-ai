# Fix · Hiện trọn ô ý tưởng trong phiên Google trên mobile

- Mục 5 của đợt rà soát Workspace. Issue [#192](https://github.com/thomasMinh1995/firstframe-ai/issues/192).
- Nhánh `fix/google-workspace-idea-fold` từ `dev` tại `bb103522818a502f1b12c9e49dc0a2ff626bf4d9`. Một PR vào `dev`, dự kiến 90–180 dòng thêm và xóa, tối đa 499. Dùng [mẫu thân PR](pr-1-body.md).

## Phạm vi và nghiệm thu

1. Với tài khoản Google có tên dài, ô ý tưởng nằm trọn trong vùng nhìn ở đầu trang 320 × 900 px. Kiểm tra cả khi tạo dự án mới từ bộ chọn và khi mở lại dự án trống. Áp dụng cùng tiêu chí ở 390 × 900 px.
2. Giữ ô nhập đủ cao, nhãn, trợ giúp và lối xem dự án mẫu. Hướng dẫn, bộ chọn dự án, nơi lưu và đăng xuất vẫn có thể dùng bằng bàn phím. Tên tài khoản dài đọc được và trang vừa chiều ngang.
3. Giữ các thao tác của Workspace và luồng đăng nhập. Xác nhận chế độ cục bộ ở 320 px và 390 px bằng fixture SQLite tạm.

## Trình tự

1. Bổ sung ca dự án mới vào `node tests/authentication.browser.cjs` với Firebase và API giả lập đang dùng trong CI. Chạy trên bản production của `dev` trước khi đổi giao diện. Kỳ vọng đỏ khi mép dưới ô ý tưởng nằm ngoài 900 px.
2. Dùng số đo của các khối đầu trang để thu gọn phần trên ô ý tưởng và kiểm tra vị trí bộ chọn sau khi tạo. Giữ kỳ vọng của browser test trước đó.
3. Chạy lại ở 320 × 900 px và 390 × 900 px trong chế độ Google. Chạy bộ browser mobile cục bộ, kiểm tra luồng hướng dẫn và `pnpm typecheck && pnpm lint && pnpm test && pnpm build && git diff --check`. Kiểm diff của PR rồi mở vào `dev`.

## Kết quả kiểm thử

- RED trên `bb10352` với Google giả lập và tên tài khoản dài. Ở 320 × 900 px, mép dưới ô ý tưởng ở 1.118 px sau khi tạo và 940 px sau khi mở lại. Ở 390 × 900 px, mép dưới ở 1.029 px sau khi tạo và 851 px sau khi mở lại.
- Bộ chọn còn mở sau khi tạo, chiếm thêm khoảng 178 px. Ngay cả khi bộ chọn đã đóng, phần đầu Workspace và chỉ dẫn thu gọn vẫn đẩy mép dưới qua màn hình ở 320 px.
- GREEN với bản production, Chrome, Firebase và API giả lập. Khi tạo hoặc mở lại, mép dưới ô nhập ở 882 px tại 320 × 900 và 793 px tại 390 × 900. Cả hai ca đo tại đầu trang với cùng tên tài khoản dài. Ô nhập vẫn cao khoảng 170 px.
- Bộ chọn tự thu gọn sau khi tạo thành công trên mobile. Ca bàn phím xác nhận tiêu điểm quay về dòng tóm tắt của bộ chọn. Các kiểm tra nơi lưu, đổi tài khoản và quyền xem công cụ đều qua.
- Bộ browser cục bộ qua 42/42 ca với fixture SQLite tạm, 21 ca ở mỗi độ rộng. Hướng dẫn bảy bước qua ở 390 px và 1280 px. Typecheck, lint, 31 bộ test frontend, build production và kiểm tra diff đều qua.

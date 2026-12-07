# Fix · Tiêu điểm khi quay lại card sau khi tải lại

- Mục P3 số 4 của đợt rà soát Workspace. Theo dõi tại [issue #226](https://github.com/thomasMinh1995/firstframe-ai/issues/226).
- Nhánh `fix/draft-reader-reload-focus` từ `origin/dev` tại `783e059c879ce28f29324007f61415709d1d1c53`. Một PR độc lập vào `dev`, dự kiến 100–175 dòng thêm và xóa, tối đa 499. Dùng [mẫu thân PR](pr-1-body.md).

## Phạm vi và nghiệm thu

1. Mở trình đọc bằng **Đọc nháp**, tải lại và kích hoạt **Quay lại card** bằng bàn phím. Tiêu điểm trở về đúng nút đã mở và nút nằm trong vùng nhìn thấy.
2. Nếu đổi phần đọc trước khi tải lại, tiếp tục đọc đúng phần đã chọn rồi quay về nút ban đầu. Khi mở bằng **Đọc nội dung** trên một card khác, quay về đúng card đó dù nội dung trùng với **Đọc nháp**.
3. Ghi nhớ nút mở riêng theo lượt tạo trong phiên trình duyệt. Khi chưa có thông tin nút mở hoặc nút đã biến mất, dùng lối quay về theo phần đọc đang có. Việc đọc và điều hướng giữ dữ liệu kịch bản theo [DESIGN.md](../../../DESIGN.md).

## Trình tự và cách kiểm

1. Mở rộng `node tests/draft-reader-content-first.browser.cjs` với fixture `ui_workspace_fixture.py` và SQLite tạm. RED trên build production của dev ở 320×900, 390×900 và 1440×900 vì **Quay lại card** chọn nhầm nút cùng đọc nội dung kịch bản.
2. Ghi nhớ nút mở bằng ID ổn định cạnh phần được đọc. Dùng lại cách chuyển tiêu điểm và cuộn của trình đọc. Chạy GREEN cùng ca, kiểm cả khi đổi phần đọc và bấm từ card khác.
3. Chạy suite browser context, bộ browser mobile và `pnpm typecheck && pnpm lint && pnpm test && pnpm build && git diff --check`. Kiểm diff toàn PR rồi mở vào `dev`.

## Kết quả kiểm thử

- Lượt context đầu ở 390 px đo tiêu điểm sau khi ô tiêu đề cảnh xuất hiện, trước khung hình chuyển tiêu điểm của trình viết. Ca xuất PDF giờ chờ đúng đích tiêu điểm rồi chạy cùng kiểm tra hiển thị.

- RED tại `783e059` với `node tests/draft-reader-content-first.browser.cjs`. Ở cả ba kích thước, mở bằng **Đọc nháp** rồi tải lại. Khi đóng trình đọc, tiêu điểm nằm ở **Đọc nội dung** của thẻ Viết kịch bản.
- GREEN trên Chrome với SQLite QA mới ở 320×900, 390×900 và 1440×900. Sau tải lại, **Quay lại card** trả tiêu điểm nhìn thấy về nút đã mở. Cả ca đổi sang một cảnh và ca mở từ thẻ Bản nháp để review đều qua. Các ca đọc và điều hướng xác nhận lượt ghi dữ liệu chỉ thuộc bước dựng fixture.
- Kiểm tra trước PR qua typecheck, lint, 31 bộ test frontend, build production và kiểm tra diff. Suite browser context và 46/46 ca browser mobile qua ở lượt cuối.

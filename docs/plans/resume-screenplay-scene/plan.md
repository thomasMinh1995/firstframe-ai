# Feature · Mở lại cảnh đang viết

- Mục P2 của đợt rà soát Workspace. Theo dõi tại [issue #200](https://github.com/thomasMinh1995/firstframe-ai/issues/200).
- Nhánh `feat/resume-screenplay-scene` từ `dev` tại `6eea4aebd705c36ab4014ade9464ced174b53414`. Một PR độc lập, dự kiến 180–270 dòng thêm và xóa, tối đa 499. Dùng [mẫu thân PR](pr-1-body.md).

## Phạm vi và nghiệm thu

1. Ghi nhớ ID cảnh đang mở theo dự án và kịch bản hiện hành trong lưu trữ của tab, cùng phạm vi với bước Workspace hiện tại. Khi tải lại ở **Viết & sửa**, mở đúng cảnh và đưa tiêu đề trình soạn vào vùng nhìn thấy. Giữ tiêu điểm trình duyệt để mobile không bật bàn phím lúc tải trang.
2. Mỗi dự án có vị trí riêng. Nếu tải lại ở một bước khác, giữ bước đó và dùng cảnh đã nhớ khi vào **Viết & sửa**.
3. Chỉ mở khi ID cảnh còn khớp đúng kịch bản. Bản mới hoặc không tìm thấy cảnh dùng danh sách chọn hiện có. Nhận nháp hay mở cảnh từ góp ý vẫn theo đúng cảnh được yêu cầu.
4. Mở lại cảnh chỉ đổi giao diện. Giữ tiêu đề, lời văn và quyền lưu của người viết. Không phát sinh lượt ghi dự án hoặc tạo nội dung.

## Trình tự và cách kiểm

1. Thêm `node tests/resume-screenplay-scene.browser.cjs` vào lượt context dùng fixture QA với SQLite riêng. Chọn cảnh thứ hai rồi tải lại ở 320×900, 390×900, 1440×900. RED trên `dev` vì bước Viết & sửa được khôi phục nhưng trình soạn cảnh đóng.
2. Dùng trạng thái chọn cảnh trong trình viết để ghi nhớ và xác minh lại ID khi mở dự án. Tái sử dụng cách cuộn dưới thanh lưu.
3. GREEN với cùng ca. Kiểm thêm hai dự án, tải lại ở Đọc & xuất, và tạo bản kịch bản khác từ cùng Dàn cảnh. Kiểm vùng nhìn thấy, tiêu điểm và số yêu cầu ghi.
4. Chạy context, bộ mobile, `pnpm typecheck && pnpm lint && pnpm test && pnpm build && git diff --check`. Kiểm diff của PR trước khi mở vào `dev`.

## Kết quả kiểm thử

- RED tại `6eea4ae`. Sau khi chọn cảnh thứ hai và tải lại, cả 320, 390 và 1440 px vẫn ở Viết & sửa nhưng hết thời gian chờ tiêu đề trình soạn cảnh.
- GREEN với cùng ca browser, Chrome và SQLite tạm ở cả ba độ rộng. Kiểm mở đúng cảnh dưới thanh lưu sau tải lại, tách hai dự án, giữ bước Đọc & xuất, dùng danh sách khi kịch bản được thay, và không gửi lượt ghi hoặc tạo nội dung. Ca mới chạy trong job browser hiện có qua suite context và chạy riêng được.
- Suite context, browser sửa lời thoại và 46/46 ca mobile đều qua. Typecheck, lint, 31 bộ test frontend, build production và kiểm tra khoảng trắng trong diff đều qua.

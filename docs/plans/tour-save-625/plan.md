# Bước Lưu của tour 7 bước · Giữ tiêu điểm và đường quay lại

[Issue #625](https://github.com/thomasMinh1995/firstframe-ai/issues/625) · Bản sửa UX giai đoạn 1 sau #617.
Một [PR độc lập](pr-1-body.md) từ `fix/tour-save-625` vào `dev`, nền `dc390f63e3cf6fe8a680810cb9dbeea5a6fec42e`.
Dự toán thêm 170–300 dòng, xóa 5–35 dòng. Tối đa 499 dòng thêm và xóa, gồm kiểm thử và tài liệu.

## Nghiệm thu

- Ở Lưu 7/7, chọn Trước, Hoàn tất hướng dẫn hoặc Bỏ qua hướng dẫn bằng bàn phím. Sau khi xoay ngang vẫn thấy nút đang chọn và viền tiêu điểm. Cuộn đọc bình thường, giữ các thao tác ở màn dọc, màn thấp và khi tăng cỡ chữ.
- Khám phá đề xuất và lịch sử đưa phần các phiên bản và mục đang chọn vào tầm nhìn sau khi đổi bước Workspace. Khi chưa có bản lịch sử vẫn mở được mục này.
- Khám phá dàn cảnh hoặc lịch sử giữ Tiếp tục hướng dẫn trong tầm nhìn, không che đích. Tiếp tục về đúng 7/7 của cùng dự án. Bỏ qua, đóng và hoàn tất vẫn hoạt động. Không tự ghi, khôi phục phiên bản hay gọi mô hình.
- Dùng lại thẻ tour, thông báo tạm dừng và thanh ghim sẵn có để tác giả không phải cuộn tìm đường về. Giữ trạng thái chờ, khóa tiếp tục và xử lý lỗi hiện tại. Theo DESIGN.md, giữ nguyên nhãn, màu theo vai trò và nội dung tác giả. Dùng Vải đầu mùa từ README và fixture tour. Không đổi API hay tiến độ lưu.

## Trình tự

1. Cách ly bằng worktree, tắt dotenv, dùng API giả lập của tour và SQLite tạm cho fixture kịch bản. Chạy hồi quy mới trước khi sửa trên bản dựng production. Đỏ khi nút đang chọn, đích lịch sử hoặc Tiếp tục hướng dẫn bị khuất.
2. Sửa và chạy lại cùng kỳ vọng. Đo vùng hiển thị trước thao tác kế tiếp, kiểm bàn phím, chạm, xoay, giảm chuyển động, tương phản, tiếng Việt và Anh tại 320 px, 390 px và desktop. Xanh khi đạt cả ba tiêu chí và dữ liệu giữ nguyên.
3. Từ frontend chạy `pnpm typecheck && pnpm lint && pnpm test && pnpm build && git diff --check`, `node tests/onboarding-seven-steps.browser.cjs`, `node tests/contextual-guide.browser.cjs`, `node tests/ui-language.browser.cjs` và `pnpm test:browser:screenplay-mobile`. Soát diff toàn PR, mở bản nháp, tự review và kiểm CI trên SHA mới nhất.

## Kết quả

- Dùng lại bản sửa và các ca kiểm tra của worktree tour-save-navigation trong checkout riêng. Bổ sung thao tác chạm và xác minh người dùng vẫn cuộn lại được sau khi đổi chiều. Dùng dự án Lá thư trong bộ dữ liệu đánh giá M3 để có cả kịch bản và lịch sử trống.
- Trên dc390f6, chạy checkSaveRotation và checkExplore với Chrome, API giả lập và bản dựng production. Viền Bỏ qua bị cắt khi xoay. Mục lịch sử ở y=823 trên màn cao 720 và y=634 trên màn cao 568. Thanh tiến độ ở y=−581 khi mở dàn cảnh trên 390 px.
- Cập nhật nền lên bc31b35 sau #598, chỉ thay đổi tài liệu. Sau sửa lần đầu, 320 × 260 còn che tiêu đề ở y=93. Tính cả tiêu đề khi đủ chỗ và ưu tiên mục có tiêu điểm khi khoảng cách quá lớn. Có kiểm thử riêng cho cả hai trường hợp trong scene-viewport.cjs.
- Chrome đạt 64/64 ca tour bảy bước và các ca hướng dẫn theo ngữ cảnh. Kiểm lại 8 ca tiếng Anh bằng checkSaveRotation và checkExplore, gồm cả thao tác chạm. Tab, Shift+Tab và Enter đi qua các mục nhìn thấy được, quay về 7/7. Kiểm thêm khi tắt giảm chuyển động. Các ca mới chỉ có GET, giữ nguyên dự án.
- Nút chính đạt 9,84∶1. Chữ trên thông báo đạt 5,95∶1. Viền tiêu điểm đạt 5,66∶1 trên thông báo và 6,47∶1 trên thẻ.
- Đã chạy các lệnh ở mục 3 của trình tự kiểm thử frontend. Typecheck, lint, 46 bộ test, build và kiểm diff đạt khi chạy riêng. Có lượt lặp bị quá hạn khi gọi pnpm trong checks-isolation.cjs và khi tải /workspace trong ui-language.browser.cjs. Giữ nguyên thời hạn và kiểm lại trên CI. Bộ kịch bản mobile dùng fixture SQLite riêng của workflow GitHub.

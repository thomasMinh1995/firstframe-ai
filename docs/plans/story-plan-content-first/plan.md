# Fix · Ưu tiên nội dung Khung truyện đã lưu

- Mục 4 của đợt rà soát Workspace theo DESIGN.md. Dùng lại [issue #172](https://github.com/thomasMinh1995/firstframe-ai/issues/172) cho tiêu chí về tiến trình Khung truyện.
- Nhánh `fix/story-plan-content-first` từ `dev` tại `768cf5c167899716be52d1664742d873a2305716`. Một PR vào `dev`, dự kiến 130–210 dòng thêm và xóa, tối đa 499. Dùng [mẫu thân PR](pr-1-body.md).

## Phạm vi và nghiệm thu

1. Khi mở Khung truyện đã lưu, cho đọc tóm tắt, Mở đầu, Phần giữa và Kết thúc trước phần Tiến trình · Story plan trên mobile và desktop. Tiến trình thu gọn khi vào bước và mở lại được bằng bàn phím.
2. Giữ phần đang chạy hoặc cần xử lý dễ thấy. Giữ bản đọc Story plan đã lưu sớm và đường xem lỗi khi góp ý chưa hoàn tất. Tiến trình của lượt nháp tự động liên quan đến Story plan được ưu tiên khi đang chạy hoặc chờ tác giả xử lý.
3. Giữ việc sửa từng mốc và đọc nhận xét đúng nguồn. Mở Khung truyện và xem tiến trình chỉ đọc dữ liệu đã có.

## Trình tự

1. Thêm ca hồi quy vào `pnpm test:browser:screenplay-mobile`. Chạy trên code `dev` với fixture SQLite tạm. Kỳ vọng test đỏ vì tiến trình đứng trước tóm tắt và các mốc của bản đã lưu.
2. Đặt tiến trình Khung truyện đã lưu sau nội dung bằng khối đang có. Giữ vị trí của trạng thái cần chú ý và luồng tạo Khung truyện có bản đọc sớm.
3. Chạy lại ở 320 px và 390 px, đối chiếu desktop và kiểm tra tiến trình khi tạo hoặc gặp lỗi. Chạy `pnpm typecheck && pnpm lint && pnpm test && pnpm build && git diff --check`. Kiểm diff của PR rồi mở vào `dev`.

## Kết quả kiểm thử

- RED tại `768cf5c`. Chạy hai ca `noi-dung-khung-truyen-truoc-tien-trinh` và `tien-do-tao-nhap` từ bộ browser mobile với fixture QA. Cả bốn lượt ở 320 px và 390 px đều lỗi. Tiến trình đứng trước tóm tắt và các mốc, còn mục tiến trình khi đang chạy lại đóng mặc định.
- GREEN với bản production, Chrome và SQLite tạm. Bộ browser mobile qua 42/42 ca, 21/21 ở mỗi độ rộng. Đã kiểm thứ tự đọc, đóng mở tiến trình bằng bàn phím và tiến trình tự mở khi lượt tạo đang xử lý Story plan.
- Hai ca về thứ tự và tiến trình đang chạy qua ở desktop 1440 px. Ở 320 px và 390 px, lỗi từ nhà cung cấp góp ý giả lập vẫn hiện cùng bản đọc đã lưu. Nội dung Khung truyện vẫn đọc được trong lúc chờ và sau khi có lỗi.
- Typecheck, lint, 31 bộ test frontend, build production và kiểm tra khoảng trắng trong diff đều qua.

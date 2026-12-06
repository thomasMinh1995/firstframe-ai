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

## Bổ sung cho PR #190 · Ca ảnh thiếu khi xuất PDF

- Loại `fix`. Cập nhật nhánh `fix/story-plan-content-first` của PR #190, giữ base `dev` tại `768cf5c167899716be52d1664742d873a2305716` làm đối chiếu. Head trước khi sửa là `b012bf9`. Dự kiến bổ sung dưới 70 dòng.
- Dùng fixture SQLite tạm. Tái hiện và ghi nhận việc ảnh đã chọn có được tải lại, nhận 404 và hiện cảnh báo khi bật lại chế độ đọc kèm ảnh. So sánh với hai lần đỏ của job `browser`.
- Sửa nguyên nhân timeout và giữ kỳ vọng hiện có trong `screenplay-image-panel.browser.cjs`. Test vẫn phải thấy cảnh báo tệp thiếu, đọc được văn bản và giữ đúng ảnh cùng phiên bản đã chốt.
- Chạy lại ca ảnh, toàn bộ ca 320 px và 390 px, cùng kiểm tra frontend. Theo dõi bốn check của commit mới và squash merge khi tất cả đều xanh.

- Theo dõi tại [issue #191](https://github.com/thomasMinh1995/firstframe-ai/issues/191).
- RED trên `768cf5c`: đặt ảnh của PDF đã giữ xa khung nhìn trong ca chẩn đoán. Sau khi bật lại đọc kèm ảnh, ảnh vẫn có `loading=lazy`, chưa tải và cảnh báo chưa hiện. Cuộn đến cảnh thì trình duyệt gửi yêu cầu, nhận 404 và hiện đúng cảnh báo. Cùng biểu hiện timeout đã xuất hiện trong hai lần chạy job browser của PR #190.
- RED trên `768cf5c` với ảnh đã giải mã trước khi bật lại. Dù đã cuộn ảnh vào màn hình, Chromium vẫn hiển thị ảnh cũ rộng 768 px trong cùng trang mà không gửi yêu cầu mới. Ca chờ cảnh báo vẫn timeout.
- Cập nhật bước chuẩn bị để mở lại bản PDF đã chọn trong trang mới, cuộn đến cảnh và xác nhận 404 của đúng URL ảnh. Giữ tải ảnh theo vị trí cuộn và các kỳ vọng về giao diện PDF.
- GREEN với fixture mới. `node tests/screenplay-image-panel.browser.cjs` qua ba lượt liên tiếp. Hai lượt chẩn đoán với ảnh đã giải mã và ảnh ngoài vùng tải đều qua. Đã xác nhận 404 và giữ các kiểm tra cảnh báo, văn bản, nguồn ảnh đã chốt và tải PDF.
- Bộ mobile qua 42/42 ca, 21 ca ở mỗi độ rộng. Typecheck, lint, 31 bộ test frontend, build production và kiểm tra diff đều qua.

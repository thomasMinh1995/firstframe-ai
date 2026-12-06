# Fix · Ưu tiên danh sách cảnh trong Viết & sửa

- Mục P3 của đợt rà soát Workspace. Theo dõi tại [issue #206](https://github.com/thomasMinh1995/firstframe-ai/issues/206).
- Nhánh `fix/writing-scenes-first` từ `dev` tại `8bbf8de714c9e14da9032e9a31e2f59214706be1`. Một PR độc lập, dự kiến 85–140 dòng thêm và xóa, tối đa 499. Dùng [mẫu thân PR](pr-1-body.md).

## Nghiệm thu

1. Khi có kịch bản, **Viết & sửa** có một nút **Đọc & xuất PDF** ở đầu trình viết. Điều hướng chung vẫn có bước Đọc & xuất. Khi chưa có kịch bản, giữ lối **Xem nguồn trước khi bắt đầu viết** để tới thao tác bắt đầu từ Dàn cảnh.
2. Đưa danh sách cảnh lên trước hướng dẫn và mục bắt đầu từ Dàn cảnh. Khi đã có kịch bản, desktop thu gọn tiến trình mặc định và vẫn mở khi đang xử lý. Cảnh đầu tiên nằm trọn trong màn 900 px với fixture kiểm thử. Giữ thông tin phiên bản và cảnh báo nguồn cần đối chiếu gần danh sách.
3. Giữ đường chọn cảnh và mở đúng trình đọc bằng bàn phím. Tiêu điểm chuyển tới trình đọc và ô chọn phiên bản như hiện tại. Điều hướng giữ nội dung đã nhập và không gửi yêu cầu AI.

## Trình tự và cách kiểm

1. Bổ sung kiểm tra thứ tự và số lối xuất vào `node tests/resume-screenplay-scene.browser.cjs`. RED trên bản production từ dev ở 320×900, 390×900 và 1440×900 vì hai nút dẫn tới trình đọc và phần hướng dẫn đứng trước danh sách.
2. Bỏ khối Bước tiếp theo khi nó trùng lối mở trình đọc và đưa danh sách cảnh lên trước. Cập nhật đường thao tác của ca author-led để dùng nút còn lại, giữ toàn bộ kỳ vọng về tiêu điểm, nội dung và lưu.
3. GREEN với cùng ca. Chạy context, author-led và 46 ca mobile trong fixture SQLite riêng. Chạy `pnpm typecheck && pnpm lint && pnpm test && pnpm build && git diff --check`, đối chiếu diff và mở PR vào `dev`.

## Kết quả kiểm thử

- RED tại `8bbf8de`. Cả ba độ rộng đều có hai nút mở trình đọc trong nội dung Viết & sửa. Danh sách cảnh đứng sau hướng dẫn và mục nguồn. Cảnh đầu tiên chưa nằm trọn trong màn 900 px.
- Phép đo sau khi gộp nút và đổi thứ tự cho thấy desktop vẫn mở sẵn tiến trình cao khoảng 211 px, đẩy đáy cảnh đầu xuống y=927 px. Bổ sung trạng thái thu gọn mặc định cho trình viết đã có kịch bản.
- GREEN với cùng ca trên Chrome, bản production và SQLite tạm ở cả ba độ rộng. Danh sách nằm trước các mục phụ, cảnh đầu nằm trọn trong màn 900 px và trong nội dung Viết & sửa chỉ có một nút mở trình đọc. Suite context qua, gồm tiêu điểm khi mở Đọc & xuất bằng bàn phím.
- Bộ mobile qua 46/46 ca. Typecheck, lint, 31 bộ test frontend, build production và kiểm tra khoảng trắng trong diff đều qua.
- Ca thủ công author-led chạy qua đoạn bắt đầu viết và xuất PDF. Cả bản dev gốc và nhánh PR đều dừng tại dòng 109 của ca, sau khi câu chữ Dàn cảnh hiện **Cần đối chiếu · Cả bản dàn cảnh** trong khi test tìm `/khác|đổi/`. Giữ nguyên kỳ vọng này. Ca thủ công nằm ngoài workflow CI.

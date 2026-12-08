# Task 9 · Thống nhất phiên bản ở Đọc & xuất và Bản đã lưu

Loại `fix` · Issue #178

- Nhánh `fix/screenplay-versions-export` từ `dev` tại `ac247a2064e46871461e2e0959eb8b79588d2db2`.
- Một PR vào `dev`, dự kiến khoảng 290 dòng thêm và xóa, tối đa 499. Thân PR theo `pr-1-body.md`.

## Phạm vi và nghiệm thu

1. Dùng nhất quán Bản hiện tại, Bản lịch sử và số phiên bản. Hiện thời điểm, tên phim, số cảnh và phiên bản dàn cảnh của đúng bản dưới ô chọn. Ngày giờ nằm trên dòng riêng. Với bản hiện tại, ghi rõ đây là lúc cập nhật dự án.
2. Dùng nhãn ngắn cho ô chọn ở 320 px và 390 px. Giữ danh sách điều hướng phiên bản desktop ở Bản đã lưu. Phân biệt bản đang đọc và bản đã chọn để xuất.
3. Tách văn bản cảnh khỏi nút Xem dàn cảnh nguồn. Bôi chọn văn bản độc lập và giữ việc mở đúng cảnh, đóng và trả tiêu điểm về nút.
4. Kiểm tra PDF tải lại dùng đúng bản đã chốt sau khi bản hiện tại đổi. Giữ các thao tác đọc và lựa chọn theo ID đã có.

## Trình tự

1. Thêm ca mobile đối chiếu cùng bản ở hai màn và tải lại PDF sau khi bản hiện tại đổi. Chạy trên baseline từ `dev` với fixture QA và SQLite tạm. Ghi lỗi đúng phạm vi.
2. Chia sẻ cách trình bày phiên bản và ô chọn. Tách riêng thao tác xem nguồn. Chỉnh đường thao tác trong test đã có để tiếp tục kiểm các kỳ vọng dữ liệu, khôi phục và tiêu điểm.
3. Chạy lại ở 320 px và 390 px cùng test Bản đã lưu. Chạy `pnpm typecheck && pnpm lint && pnpm test && pnpm build && git diff --check`. Đối chiếu diff rồi mở PR vào `dev`.

## Kết quả kiểm chứng

- RED tại `ac247a2`: 32/34 ca mobile qua. Hai ca mới lỗi ở 320 px và 390 px vì bản hiện tại còn ghi Bản đang lưu.
- GREEN trên bản production với Chrome và SQLite tạm. 34/34 ca mobile qua, 17/17 ở mỗi chiều rộng. Ca mới kiểm hết phần thông tin ở hai màn, nút nguồn riêng và PDF tải lại giống bản đã chốt sau khi sửa bản hiện tại.
- Suite Bản đã lưu qua ở 320 px, 390 px, 897 px và 1280 px. Suite đọc và xuất PDF kèm ảnh cũng qua. Typecheck, lint, 31 suite frontend, production build và diff check đều qua.

# Fix — Xem trước và xác nhận phương án sửa

- Nhánh `fix/screenplay-revision-preview`, base `dev`, baseline `cf4ca2795e471090cd7244baee8e0b2c6f95b422` sau PR #167.
- Issue [#168](https://github.com/thomasMinh1995/firstframe-ai/issues/168). Một PR độc lập, dự toán 150–260 dòng thêm + xóa. Thân PR dùng [pr-1-body.md](pr-1-body.md).
- Phạm vi là lúc tác giả chọn dùng phương án sửa đoạn hoặc toàn cảnh trong **Viết & sửa**. Tái dùng luồng lưu, áp dụng và hoàn tác hiện có.

## Nghiệm thu

1. **Xem trước khi áp dụng** mở bước đối chiếu có tên cảnh, phạm vi và phần trước/sau. Với phương án giới hạn theo đoạn hoặc lời thoại, chỉ hiện các đoạn được chọn trong bảng đối chiếu. Với phương án toàn cảnh, hiện đủ cảnh.
2. **Quay lại** giữ phương án riêng để tác giả tiếp tục chỉnh hoặc xem. Mở xem trước và quay lại chỉ thay đổi giao diện. **Dùng phương án và lưu** chỉ xuất hiện trong bước xác nhận.
3. Lệnh áp dụng dùng đúng nội dung đã xem. Khi phương án hoặc nguồn thay đổi, cần đọc lại trước khi xác nhận. Giữ ràng buộc phạm vi từ server và luồng hoàn tác hiện có.
4. Bước xem trước có tiêu điểm rõ, trình bày vừa màn 320 px và 390 px.

## Kiểm chứng

- Dùng SQLite tạm và provider giả của fixture QA. RED trên dev bằng `pnpm test:browser:screenplay-mobile`. Ca mới đỏ ở cả hai kích thước vì luồng sửa đoạn đã có nút áp dụng trước bước xác nhận.
- GREEN cùng ca. Kiểm phạm vi hiển thị, xem trước và quay lại giữ bản viết, xác nhận áp dụng đúng đoạn, và xem trước toàn cảnh. Bổ sung thao tác xem trước cho các test đang áp dụng phương án, giữ nguyên kỳ vọng về nội dung/lưu/hoàn tác.
- Chạy `pnpm typecheck && pnpm lint && pnpm test && pnpm build && git diff --check` trong `frontend/`. Chạy thêm suite `dialogue-revision.browser.cjs` theo fixture CI để kiểm chỉnh riêng, áp dụng và hoàn tác.

### Kết quả trên dữ liệu QA

- RED tại `cf4ca27`: 20 ca cũ qua. Ca mới đỏ ở cả hai kích thước vì nút **Dùng phương án và lưu** đã hiện trước khi xem và xác nhận.
- GREEN: 22/22 ca browser mobile qua. Ca mới kiểm nội dung trước/sau của đúng lời thoại, xem trước toàn cảnh, quay lại, xác nhận áp dụng và khoá xác nhận khi nguồn đã đổi.
- Ca desktop chỉnh riêng lời thoại, áp dụng đúng nội dung và hoàn tác đã qua. Typecheck, lint, 31 bộ test frontend, production build và diff check đã qua.

# Viết & sửa · [#419](https://github.com/thomasMinh1995/firstframe-ai/issues/419)

PR 6 của [kế hoạch Indigo & Peach](plan.md) · [Mẫu PR](pr-6-body.md). Loại fix, `fix/indigo-writer` → `dev`, dự toán 470 dòng thêm + xóa, trần 499. Phụ thuộc #423 và #424 đã squash vào `origin/dev` tại `80212a0eadf4aebedfabd0330a11044bfcb63580`. Mở nháp, chờ duyệt riêng trước khi squash.

## Mục tiêu và cách kiểm

- Đưa chữ đang viết sát danh sách cảnh, bớt thao tác phụ phía trước. Giữ editor liền mạch, editor dạng khối, chuyển cảnh và phím tắt. Phân biệt cảnh đang chọn, bản tác giả và đề xuất. Giữ Courier New cho thoại, hành động và người nói theo [DESIGN.md](../../../DESIGN.md).
- Dùng lại ScreenplayEditor, ContinuousSceneEditor, ReviewPanel và CSS FirstFrame. Tham khảo lưới, khoảng cách và phân cấp hành động trong kế hoạch. Bảng B dùng chàm cho cảnh chọn, đào trên chàm, giấy kem cho trang viết và màu focus, lỗi hiện có. Nội dung từ [Vải đầu mùa](../../../frontend/app/sampleProject.ts) và fixture Lá thư ngày mưa của bộ kiểm thử kịch bản.
- Chưa có kịch bản cho bắt đầu từ dàn cảnh. Khi chưa chọn cảnh, giữ hướng dẫn chọn. Khi sửa, giữ trạng thái chưa lưu và dữ liệu qua đổi cảnh, mở và đóng góp ý. Giữ yêu cầu AI tường minh, trạng thái chờ, nguồn, lỗi và thử lại. Cho kiểm phạm vi và so sánh trước khi xác nhận. Trên màn hẹp dùng hộp thoại có lối đóng, màn rộng giữ bảng góp ý cạnh trang viết.
- Đỏ → xanh trong `node tests/screenplay-mobile.browser.cjs` tại writerFocus. Khi chọn cảnh, cần nhìn thấy nội dung đầu tiên trước hướng dẫn bắt đầu bản khác, tiêu điểm rõ và cảnh đang chọn không nhập nhằng. Giữ toàn bộ kỳ vọng cũ.
- Checkout sạch, `npm ci` theo lockfile. Kiểm tên tệp .env, tắt dotenv, chạy ui_workspace_fixture.py với SQLite tạm và dịch vụ giả. Chụp cặp ảnh ở 320, 390, 768, 1440 px. Kiểm tràn, câu dài, tương phản chữ ≥ 4,5:1 và focus ≥ 3:1. Dùng Tab, Shift+Tab, Enter, Space và Escape qua đổi cảnh, viết, góp ý và xem phương án.
- Từ frontend chạy `pnpm typecheck && pnpm lint && pnpm test && pnpm build && git diff --check`, mobile 320/390 và các ca về nguồn, focus, sửa thoại. Kiểm diff với dev, tự review và theo dõi CI trên head cuối.

## Kiểm thử cục bộ · 14/12/2026

- Trên `80212a0`, `writerFocus` đỏ ở cả hai khổ vì dòng thoại đầu nằm dưới thao tác bắt đầu bản khác, vượt khung cao 900 px. Sau sửa, vị trí đầu ô thoại ở 320/390 lần lượt từ 1.418/1.396 xuống 695/692 px. Cùng bộ kiểm đạt 48/48. Ca `screenplay-assistance-source-context` đỏ ở 320 do mở trích dẫn chưa chuyển tiêu điểm tới nguồn đã giữ, xanh tại 320/390/1440, kể cả khi đóng và quay lại nút gọi.
- Chrome headless, SQLite mới cho từng lượt, dịch vụ giả chạy cục bộ, không có dotenv tự nạp. Với 4 cảnh Vải đầu mùa, khổ 320/390/768/1440 × 900 px, kiểm đủ 32 cặp ảnh không tràn ngang ở bản sau. Đầu ô hành động đầu tiên cách đầu trang 739/718/739/623 px.
- Dùng Tab, Shift+Tab, Enter, Space và Escape ở cả 4 khổ để vào Viết & sửa, chuyển cảnh, xem nguồn, chọn phạm vi, xem trước rồi quay lại. Tiêu điểm hiện rõ và trở lại đúng nút. Bản viết không đổi khi xem thử. Đoạn dài giữ nguyên khi đổi cảnh rồi trở về.
- Các cặp chữ và nền đạt WCAG 2.2 AA. Chữ trên giấy kem 15,08∶1, chữ phụ 6,80∶1, chữ sáng và đào trên chàm 14,52 và 9,21∶1. Chữ nút chính thường, rê và nhấn 9,84 / 13,18 / 15,21∶1. Viền focus trên giấy kem, nền trang và nền nhạt 6,47 / 5,94 / 5,66∶1.
- Đạt chuỗi kiểm frontend nêu trên, gồm 39 bộ test. Qua thêm `screenplay-context`, `screenplay-assistance-action-order`, `screenplay-image-panel` và `dialogue-revision`. Tự rà và sửa tình trạng thanh lưu che tiêu điểm khi lùi bằng Shift+Tab, tràn ngang 4 px ở ghi chú trong bảng góp ý.

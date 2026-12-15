# Bản đã lưu và Đọc & xuất · Indigo & Peach

PR 7 · [#420](https://github.com/thomasMinh1995/firstframe-ai/issues/420) · fix · `fix/indigo-library-reader` → `dev`. Sau [#424](https://github.com/thomasMinh1995/firstframe-ai/pull/424), lấy `origin/dev` tại `80212a0eadf4aebedfabd0330a11044bfcb63580`. Dự toán 440 dòng thêm + xóa, giới hạn 499. Dùng [mẫu PR](pr-7-body.md), chờ xác nhận mới trước khi squash.

## Mục tiêu và nghiệm thu

- Theo [kế hoạch B](plan.md) và [DESIGN.md](../../../DESIGN.md), dành chiều rộng cho toàn văn, phân cấp bản đang đọc, nguồn, khôi phục và bản PDF đã chốt. Dùng CSS hiện có, lưới responsive cùng khoảng cách và phân cấp thao tác như Bootstrap. Giữ chữ kịch bản và tiêu đề trình đọc theo quy ước. Dùng lại ScreenplayVersionInfo, ScreenplayVersionSelect, SavedScript và SavedLibrary.
- Dùng ý tưởng, dàn cảnh, lời thoại của Vải đầu mùa từ [sampleProject.ts](../../../frontend/app/sampleProject.ts) và dữ liệu QA có phiên bản của repo. Dùng biến màu đã duyệt cho nền chàm, nhấn đào, giấy, mực, trường, focus và lỗi.
- Chưa có kịch bản thì mở Dàn cảnh. Với bản hiện tại và lịch sử, đọc đủ chữ, trả focus sau xem nguồn, chỉ khôi phục khi người viết chọn. Đổi bản giữ đúng ảnh. Ảnh thiếu phải giữ chữ. Khôi phục lỗi cho thử lại, thành công công bố bản mới.
- Trong Đọc & xuất, đọc và đối chiếu trước khi xác nhận. Giữ trạng thái có sửa chưa lưu, thiếu dữ liệu, đang đối chiếu ảnh, chưa rõ kết quả hoặc lỗi tải. Cho kiểm tra và tải lại đúng bản đã chốt. Không đổi API, dữ liệu, lượt gọi AI hoặc logic PDF.

## Kiểm thử

- Trên baseline rồi trên nhánh, chạy `node tests/saved-library.browser.cjs` với ca readerHierarchy. Đỏ khi phần nguồn hoặc phiên bản lấn chỗ đọc, màu nhận diện bản đang xem sai vai trò. Xanh khi từng màn cho đọc dòng đầu, phiên bản và thao tác nguồn phân biệt rõ, đúng thứ tự, không tràn.
- Chrome 320/390/768/1440 px, ảnh trước và sau, Tab, Shift+Tab, Enter, Space, Escape, focus khi đối chiếu và tải lại, chữ Việt dài. Kiểm WCAG 2.2 AA với chữ ≥ 4,5:1, viền và focus ≥ 3:1.
- Checkout sạch, npm ci theo lockfile, không nạp dotenv, SQLite tạm riêng theo ui_workspace_fixture.py. Chạy `pnpm typecheck && pnpm lint && pnpm test && pnpm build && git diff --check`, suite mobile 320/390 và browser liên quan. Kiểm toàn bộ diff và CI theo [quy trình chung](plan.md).

- Kiểm bổ sung sau khi gặp lỗi bàn phím. Trong readerHierarchy, Tab từ nút kiểm tra nguồn phải mở đường tới danh sách PDF đã giữ. Enter mở, Tab tới bộ chọn, Space thu lại. Lối tắt từ Phần cần xem mở đúng mục và đưa focus tới nhãn mở.

## Kết quả kiểm #420 trước khi mở PR

- Trên `80212a0`, readerHierarchy đỏ ở 320 × 900 vì dòng đầu kết thúc tại y=1028. Ca bổ sung cũng đỏ vì Tab bỏ qua mục PDF. Chuyển đích Phần cần xem sang summary gốc, giữ Enter và Space. Sau sửa, cả hai ca xanh ở 320/390/768/1440, dòng đầu kết thúc tại 729/707/751/620 px.
- Đối chiếu 32 cặp ảnh Chrome với dev và mẫu B. Giữ giấy kem, khung chàm, điểm nhấn đào và phông kịch bản. Với Vải đầu mùa ở 320 px, đoạn đầu hiện từ y=722 thay cho y=1001. Cả bốn chiều rộng đều không tràn ngang. Tương phản chữ kịch bản 15,08:1, nhãn thiếu ảnh 6,24:1, viền trường 4,27:1 và focus bộ chọn 9,68:1.
- Tab, Shift+Tab, Enter, Space, Escape qua bản cũ, nguồn, khôi phục, đối chiếu ảnh và tải PDF ở bốn cỡ đều đạt. Giả lỗi tải 503, tải lại trùng từng byte với PDF của bản cũ đã chọn trên SQLite tạm. Chỉ ghi khi chọn bản, không gọi AI.
- Đạt typecheck, lint, 39 bộ frontend, build và diff check. Đạt 48/48 ca mobile sau khi giữ đúng kiểu chữ nhãn Đọc & xuất. Đạt suite Google giả lập, thư viện, liên kết khôi phục, lỗi lưu, thử lại, thiếu cảnh, hình minh họa, PDF và phông chữ.

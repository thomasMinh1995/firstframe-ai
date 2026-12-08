# Fix · Mở đúng bản lịch sử để khôi phục kịch bản

- Mục P2 số 3 của đợt rà soát Workspace. Theo dõi tại [issue #224](https://github.com/thomasMinh1995/firstframe-ai/issues/224).
- Nhánh `fix/screenplay-history-restore-link` từ `origin/dev` tại `5d2478d2aa80d65ccc4137dcfcdf8067a5b8acec`. Một PR độc lập vào `dev`, dự kiến 220–360 dòng thêm và xóa, tối đa 499. Dùng [mẫu thân PR](pr-1-body.md).

## Phạm vi và nghiệm thu

1. Khi bản lịch sử thiếu nội dung để xuất, đặt lối **Mở bản lịch sử trong Bản đã lưu** cạnh lý do bị chặn. Mở đúng dự án, tab **Kịch bản** và ID của bản đang đọc, kể cả khi nhiều bản có cùng số phiên bản.
2. Đưa tiêu điểm tới thông tin phiên bản đã mở, hỗ trợ tải lại theo cùng đường dẫn. Điều hướng xem bản đã lưu giữ quy trình lưu dự án hiện có. Khôi phục chỉ thực hiện khi tác giả bấm nút tương ứng.
3. Sau khi khôi phục, đưa tác giả về bản hiện tại mới và loại ID bản cũ khỏi đường dẫn. Với ID phiên bản không tồn tại, dùng bản hiện tại của dự án. Theo [DESIGN.md](../../../DESIGN.md).

## Trình tự và cách kiểm

1. Thêm ca `node tests/screenplay-history-restore-link.browser.cjs` vào suite context. Dùng fixture `ui_workspace_fixture.py` và SQLite tạm với hai bản lịch sử trùng số. RED trên bản production của dev vì thông báo thiếu lối mở đúng phiên bản.
2. Nối lối mở với lượt điều hướng của Workspace và chọn phiên bản theo ID trong thư viện. Chạy GREEN cùng ca ở 320×900, 390×900 và 1440×900. Kiểm tiêu điểm, tải lại, lượt đọc riêng, khôi phục đúng ID và lỗi ID không còn.
3. Chạy suite context, Bản đã lưu, browser mobile và `pnpm typecheck && pnpm lint && pnpm test && pnpm build && git diff --check`. Kiểm diff toàn PR rồi mở vào `dev`.

## Kết quả kiểm thử

- Hai lượt mobile đầu timeout ở ca `chon-luot-tao-nhap` tại 390 px. Sau khi tải lại, Workspace đã tự mở bảng tiến độ trong lúc test cố mở menu lại. Ca kiểm giờ chờ ô chọn đã khôi phục, với cùng kỳ vọng về nhãn, lượt tạo và lượt ghi dữ liệu.

- RED tại `5d2478d` với `node tests/screenplay-history-restore-link.browser.cjs`. Cả ba kích thước xác nhận bản lịch sử bị chặn xuất và không tìm thấy liên kết mở đúng ID.
- GREEN trên Chrome với fixture SQLite mới ở 320×900, 390×900 và 1440×900. Tab từ lý do bị chặn tới liên kết, Enter mở đúng ID dù trùng số phiên bản. Thông tin bản đọc nhận tiêu điểm, tải lại giữ ID, lượt đọc giữ revision và thao tác khôi phục tạo bản hiện tại từ đúng lịch sử. ID không còn trong dự án mở về bản hiện tại.
- Kiểm tra trước PR qua typecheck, lint, 31 bộ test frontend, build production và kiểm tra diff. Suite browser context, suite Bản đã lưu và 46/46 ca browser mobile đều qua ở lượt cuối.

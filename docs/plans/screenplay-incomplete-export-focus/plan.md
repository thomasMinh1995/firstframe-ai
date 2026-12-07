# Fix · Tiêu điểm khi bản đọc còn cảnh chưa viết

- Mục P2 số 1 của đợt rà soát Workspace sau PR #219. Theo dõi ở [issue #220](https://github.com/thomasMinh1995/firstframe-ai/issues/220).
- Nhánh `fix/screenplay-incomplete-export-focus` từ `origin/dev` tại `927eb51e544b312f5e216ff74528934911ab1390`. Một PR độc lập vào `dev`, dự kiến 90–160 dòng thêm và xóa, tối đa 499. Dùng [mẫu thân PR](pr-1-body.md).

## Phạm vi và nghiệm thu

1. Khi bản đang đọc thiếu tiêu đề cảnh, nội dung hoặc người nói, **Bước tiếp theo** và **Phần cần xem → Chọn bản xuất** đưa tiêu điểm tới lý do bị chặn đang nhìn thấy trong trình đọc.
2. Ở bản hiện tại, Tab từ lý do tới **Quay lại sửa cảnh n**. Enter mở đúng cảnh và đưa tiêu điểm tới chỗ viết. Cả ba thao tác chỉ điều hướng.
3. Khi bản đọc đủ điều kiện, đường tắt vẫn tới **Chọn bản đã đọc & tải PDF**. Lỗi lưu giữ đích hiện có. Dùng lại nội dung hướng dẫn của bản đang đọc theo [DESIGN.md](../../../DESIGN.md).

## Trình tự và cách kiểm

1. Thêm ca vào bộ context hiện có. Tạo kịch bản QA có cảnh đầu dài và cảnh hai chưa viết bằng fixture `ui_workspace_fixture.py`. Dùng Chrome với SQLite tạm và chạy `node tests/screenplay-export-save-focus.browser.cjs --incomplete` trên build production của dev. RED ở 320×900, 390×900, 1440×900 vì tiêu điểm vẫn ở nút đường tắt ngoài màn hình.
2. Dùng thông báo còn thiếu nội dung làm đích khi nó hiện cho bản đọc đã chọn. Giữ thứ tự ưu tiên của lỗi lưu và dùng lại cách cuộn tới đích của Workspace.
3. GREEN với cùng ca. Kiểm đích nhìn thấy dưới thanh lưu, thứ tự Tab, cảnh được mở và dự án giữ cùng phiên lưu. Chạy bộ browser context và bộ mobile 320 px, 390 px.
4. Chạy `pnpm typecheck && pnpm lint && pnpm test && pnpm build && git diff --check`. Đo tổng số dòng của diff với `origin/dev` rồi mở PR.

## Kết quả kiểm thử

- RED tại `927eb51` với ca `--incomplete`. Ở 320, 390 và 1440 px, thông báo đã nhìn thấy nhưng tiêu điểm vẫn nằm trên đường tắt ở −2058, −1922 và −968 px tính từ mép trên viewport.
- GREEN với cùng ca trên Chrome và SQLite QA mới ở cả ba kích thước. Hai lối chọn bản xuất cùng đưa tiêu điểm tới lý do. Tab đi tới nút sửa cảnh, Enter đưa tiêu điểm vào tiêu đề cảnh 2, revision và danh sách bản xuất đã chốt giữ nguyên. Bộ browser context cũng qua.
- Kiểm tra trước PR qua cả chuỗi typecheck, lint, 31 bộ test frontend, build production và kiểm tra diff. Bộ browser mobile qua 46/46 ca ở 320 px và 390 px.

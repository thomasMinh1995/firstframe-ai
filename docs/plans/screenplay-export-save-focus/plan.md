# Fix · Tiêu điểm lỗi lưu khi chọn bản xuất PDF

- Mục P2 của đợt rà soát Workspace sau PR #207. Theo dõi tại [issue #210](https://github.com/thomasMinh1995/firstframe-ai/issues/210).
- Nhánh `fix/screenplay-export-save-focus` từ `origin/dev` tại `e8b462797ce065baa8e6e903506e549fa68f5236`. Một PR độc lập vào `dev`, dự kiến 160–240 dòng thêm và xóa, tối đa 499. Dùng [mẫu thân PR](pr-1-body.md).

## Phạm vi và nghiệm thu

1. Khi lưu thất bại, kích hoạt đường tắt chọn bản xuất bằng bàn phím đưa tiêu điểm đến lý do lỗi đang nhìn thấy. Một lần Tab đi tới **Thử lưu lại** ngay cạnh thông báo. Áp dụng cả **Bước tiếp theo** và **Phần cần xem**.
2. Đường tắt chỉ điều hướng, giữ phần người viết đang sửa. Enter trên **Thử lưu lại** dùng luồng lưu hiện có. Khi lưu thành công, tiêu điểm trở về trạng thái lưu. Tác giả chủ động xem rồi chọn bản xuất.
3. Khi lưu bình thường, đường tắt vẫn tới nút chọn bản ở dưới toàn văn. Giữ quy tắc chọn đúng bản đã đọc và tải lại bản PDF đã chốt theo [DESIGN.md](../../../DESIGN.md).

## Trình tự và cách kiểm

1. Thêm `node tests/screenplay-export-save-focus.browser.cjs` vào suite context hiện có. Dùng Chrome với fixture `ui_workspace_fixture.py`, SQLite tạm và lỗi PUT 503 giả lập. RED trên bản production của dev ở 320×900, 390×900 và 1440×900 vì Enter rời vùng đọc, tiêu điểm vẫn ở đường tắt ngoài màn hình.
2. Dùng lại lỗi và nút thử lưu của thanh lưu. Khi lỗi đang hiện, chuyển hai lối chọn bản xuất tới thông báo đó. Giữ trạng thái bản đọc và lưu đang có.
3. GREEN với cùng ca, kiểm tiêu điểm nhìn thấy, thứ tự Tab, giữ lời văn, thao tác retry và đường tắt bình thường. Chạy suite context và mobile, kiểm thêm luồng chọn bản PDF sẵn có.
4. Chạy `pnpm typecheck && pnpm lint && pnpm test && pnpm build && git diff --check`. Kiểm diff toàn PR rồi mở vào `dev`.

## Kết quả kiểm thử

- RED tại `e8b4627` với `node tests/screenplay-export-save-focus.browser.cjs`. Ở 320, 390 và 1440 px, Enter để tiêu điểm ở đường tắt với mép trên lần lượt tại −348, −187 và −104 px trong viewport.
- GREEN với cùng ca trên Chrome và SQLite tạm. Cả hai lối chọn bản xuất đều đưa tới thông báo lỗi đang nhìn thấy. Tab đến nút thử lưu, Enter chỉ lưu phần đang sửa, sau đó đường tắt đưa tới nút chọn bản như trước.
- Suite context và 46/46 ca browser mobile qua, gồm các ca đổi phiên bản và xuất PDF. Chuỗi typecheck, lint, 31 bộ test frontend, build production và kiểm tra diff cũng qua.

# Fix · Tiêu điểm khi thử lưu lại thất bại

- Mục P2 số 2 của đợt rà soát Workspace. Theo dõi tại [issue #222](https://github.com/thomasMinh1995/firstframe-ai/issues/222).
- Nhánh `fix/save-retry-keyboard-focus` từ `origin/dev` tại `c4315b478e1ab96480d9bdc7cd10d27c15eaafd0`. Một PR độc lập vào `dev`, dự kiến 60–120 dòng thêm và xóa, tối đa 499. Dùng [mẫu thân PR](pr-1-body.md).

## Phạm vi và nghiệm thu

1. Khi người viết kích hoạt **Thử lưu lại** bằng bàn phím, đưa tiêu điểm tới trạng thái lưu đang nhìn thấy. Trạng thái báo kết quả của lượt thử và thông báo chi tiết vẫn ở cạnh nút.
2. Nếu thử lưu thất bại, Tab từ trạng thái tới **Thử lưu lại**. Enter gửi lượt lưu tiếp theo. Khi lưu thành công, trạng thái **Đã lưu** nhận tiêu điểm và trình đọc hiển thị nội dung vừa lưu.
3. Mỗi lần Enter gửi đúng một lượt thử. Trong lúc đang lưu, nút vẫn dùng trạng thái khóa gốc của trình duyệt. Theo bố cục lỗi, hành động và tiêu điểm của [DESIGN.md](../../../DESIGN.md).

## Trình tự và cách kiểm

1. Bổ sung ca `node tests/screenplay-export-save-focus.browser.cjs --retry-failure` vào suite context. Dùng Chrome với fixture `ui_workspace_fixture.py`, SQLite tạm và hai phản hồi PUT 503 phân biệt được. RED trên build production của dev ở 320×900, 390×900 và 1440×900 vì sau lỗi lượt thử, tiêu điểm rơi về trang.
2. Dùng lại trạng thái lưu làm đích trước khi nút bị khóa. Chạy GREEN cùng ca, kiểm tiêu điểm nhìn thấy, Tab về nút, bảo toàn phần đang sửa, lưu thành công và đường tắt xuất bình thường.
3. Chạy suite context, suite browser mobile, và `pnpm typecheck && pnpm lint && pnpm test && pnpm build && git diff --check`. Kiểm diff toàn PR rồi mở vào `dev`.

## Kết quả kiểm thử

- RED tại `c4315b4` với ca `--retry-failure`. Ở 320, 390 và 1440 px, trạng thái báo lỗi đã nhìn thấy nhưng sau phản hồi 503 lần hai, tiêu điểm rơi về trang.
- GREEN với cùng ca trên Chrome và SQLite QA mới ở cả ba kích thước. Tiêu điểm và viền hiển thị ở trạng thái lưu, Tab tới nút thử lưu. Lượt lỗi giữ revision đã lưu. Enter lần tiếp theo lưu đúng tiêu đề tác giả vừa sửa, đưa tiêu điểm tới **Đã lưu** và giữ lối chọn bản xuất bình thường. Suite browser context cũng qua.
- Kiểm tra trước PR qua typecheck, lint, 31 bộ test frontend, build production, bộ browser context và kiểm tra diff. Bộ browser mobile qua 46/46 ca ở 320 px và 390 px.

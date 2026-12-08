# Fix · Tiêu điểm sau khi khôi phục kịch bản trong Bản đã lưu

- Mục P2 của đợt rà Workspace sau PR #207. Theo dõi tại [issue #214](https://github.com/thomasMinh1995/firstframe-ai/issues/214).
- Nhánh `fix/screenplay-library-restore-focus` từ `origin/dev` tại `b16dd72c3c594a85d600374ca8750c067c125211`. Một PR độc lập vào `dev`, dự kiến 100–180 dòng thêm và xóa, tối đa 499. Dùng [mẫu thân PR](pr-1-body.md).

## Phạm vi và nghiệm thu

1. Nhấn Enter trên **Khôi phục kịch bản này** trong Bản đã lưu. Khi thành công, thông báo ngay cạnh phần phiên bản ghi rõ số **Bản hiện tại** trả về từ máy chủ. Tiêu điểm và thông báo nằm trong vùng nhìn thấy.
2. Sau một lần Tab, tiếp tục vào nội dung bản đã lưu. Khi đổi bản, đổi loại nội dung hay đổi dự án, bỏ thông báo của lượt trước. Khi khôi phục thất bại, giữ bản lịch sử đang đọc và hiển thị lỗi hiện có.
3. Giữ quy tắc khôi phục của [DESIGN.md](../../../DESIGN.md), gồm giữ bản hiện tại trước đó trong lịch sử, cùng Story plan và Dàn cảnh. Phạm vi là màn Bản đã lưu.

## Trình tự và cách kiểm

1. Bổ sung ca bàn phím vào `frontend/tests/saved-library.browser.cjs`, đã chạy trong job browser. RED trên build production của dev ở 320×900, 390×900 và 1440×900 khi bản hiện tại tăng số phiên bản nhưng thiếu thông báo và tiêu điểm rơi khỏi vùng đọc.
2. Dùng phiên bản đã xác nhận trong phản hồi khôi phục và đưa tiêu điểm tới thông báo sau khi trình đọc chuyển sang bản hiện tại. Giữ luồng lỗi đang có.
3. GREEN cùng ca, kiểm thêm khôi phục qua API fixture QA dùng SQLite tạm. Chạy suite mobile và `pnpm typecheck && pnpm lint && pnpm test && pnpm build && git diff --check`. Kiểm diff toàn PR rồi mở vào `dev`.

## Kết quả kiểm thử

- RED tại `b16dd72` với `node tests/saved-library.browser.cjs`. Ở 320×900, 390×900 và 1440×900, bản hiện tại tăng lên phiên bản 4 nhưng chưa có thông báo. Tiêu điểm thuộc `BODY`.
- GREEN với cùng kỳ vọng trên Chrome. Thông báo hiện đúng phiên bản 4, nhận tiêu điểm trong vùng nhìn thấy và Tab tiếp tục trong vùng đọc. Ca 409 giữ bản lịch sử và thông báo lỗi. Ca API với SQLite tạm xác nhận cả ba độ rộng, bản trước nằm trong lịch sử và Story plan cùng Dàn cảnh được giữ.
- Suite Bản đã lưu qua ở cả ba độ rộng yêu cầu và hai độ rộng desktop sẵn có. 46/46 ca browser mobile, typecheck, lint, 31 bộ test frontend, build production và kiểm tra diff đều qua.

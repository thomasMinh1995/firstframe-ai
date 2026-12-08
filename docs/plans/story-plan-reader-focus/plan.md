# Fix · Bản đọc sớm và tiêu điểm trong Story plan

- Mục P2 của đợt rà Workspace sau PR #207. Theo dõi tại [issue #212](https://github.com/thomasMinh1995/firstframe-ai/issues/212).
- Nhánh `fix/story-plan-reader-focus` từ `origin/dev` tại `d2a0ea70f6c3ce863bf3ffe04e2de7f49f0bd50c`. Một PR độc lập vào `dev`, dự kiến 140–230 dòng thêm và xóa, tối đa 499. Dùng [mẫu thân PR](pr-1-body.md).

## Phạm vi và nghiệm thu

1. Chỉ hiện bản đọc sớm ở **Story plan**, cả khi đang góp ý lẫn khi kết quả đã lưu. Đổi bước rồi quay lại vẫn đọc đúng lượt. Khi chuyển bước giữa chừng, giữ lối **Xem tiến độ** ở thanh lưu.
2. Cung cấp nút **Mở bản đọc sớm** trong Story plan cho bản hiện tại. Khi mở bằng nút này, tiêu điểm đến tiêu đề bản đọc. Khi đóng, tiêu điểm trở về đúng nút mở, kể cả khi bản đọc được hiển thị tự động từ bước Làm rõ. Sau khi đóng, vẫn xem được bản đang viết và các đề xuất đã lưu trong Story plan.
3. Giữ nội dung bản đang viết, phản hồi đã lưu và quyền chủ động nhận đề xuất. Điều hướng, đóng và mở lại chỉ đổi giao diện, không lưu hoặc yêu cầu AI.

## Trình tự và cách kiểm

1. Thêm `node tests/story-plan-reader-focus.browser.cjs` vào suite context hiện có. Dùng Chrome và `ui_workspace_fixture.py` với SQLite tạm. RED trên build production của `dev` ở 320×900, 390×900 và 1440×900 khi bản đọc vẫn hiện ở bước khác và đóng xong mất tiêu điểm.
2. Giữ bản đọc ngoài vùng khóa sửa khi góp ý đang chạy, giới hạn hiển thị theo bước Story plan và dùng chung cơ chế cuộn, trả tiêu điểm hiện có cho nút mở và tiêu đề.
3. GREEN với cùng ca. Kiểm đổi bước khi đang góp ý và sau khi lưu kết quả, mở lại bằng bàn phím, giữ đúng bản và chỉ một yêu cầu tạo đề xuất.
4. Chạy suite context, browser mobile và `pnpm typecheck && pnpm lint && pnpm test && pnpm build && git diff --check`. Kiểm diff toàn PR rồi mở vào `dev`.

## Kết quả kiểm thử

- RED tại `d2a0ea7` với `node tests/story-plan-reader-focus.browser.cjs`. Ở cả ba độ rộng, bản đọc vẫn hiện trong Viết & sửa cả trước và sau khi góp ý hoàn tất. Quay lại và đóng đều không đưa tiêu điểm đúng đích.
- GREEN với cùng kỳ vọng trên Chrome và SQLite tạm. Đổi bước giữa lúc góp ý không đổi lượt. Quay lại Story plan đọc đúng bản, Enter mở đúng tiêu đề và đóng trả tiêu điểm về cùng nút mở. Bản đang viết giữ nguyên và chỉ có một yêu cầu tạo đề xuất.
- Kiểm thêm đóng và mở lại trong lúc góp ý còn chạy ở cả ba độ rộng. Suite context với fixture mới và 46/46 ca mobile đều qua. Typecheck, lint, 31 bộ test frontend, build production và diff đều qua.

# Fix · Timeout khi mở Dàn cảnh trong ca hoàn tác

- Lỗi CI trên `dev` sau PR #229. Theo dõi tại [issue #240](https://github.com/thomasMinh1995/firstframe-ai/issues/240) và [log browser](https://github.com/thomasMinh1995/firstframe-ai/actions/runs/47769890408/job/146463578637).
- Nhánh `fix/scene-outline-undo-navigation-timeout` từ `origin/dev` tại `c69a24ac1e8527ae9492e19d16a77306d94c744c`. Một PR vào `dev`, dự kiến 35–70 dòng thêm và xóa, tối đa 499. Dùng [mẫu thân PR](pr-1-body.md).

## Phạm vi và nghiệm thu

1. Trong `openOutline`, chờ đúng ID dự án và vùng Workspace có thể tương tác. Trên mobile, chờ nút **Đổi bước** xuất hiện ở thanh lưu rồi mở menu và chọn **Dàn cảnh**.
2. Giữ các kỳ vọng về vị trí, ID và nội dung cảnh đã hoàn tác, tiêu điểm bàn phím và sửa tiếp sau khi xóa. Kiểm ở 320×900, 390×900 và 1440×900.

## Trình tự và cách kiểm

1. Dùng `ui_workspace_fixture.py` với SQLite tạm. Tạo bản chạy tạm của `scene-outline-undo.browser.cjs` chỉ để giữ phản hồi GET dự án ở 390 px. RED tại commit nền vì menu thu lại khi đúng dự án được nạp.
2. Thêm bước chờ trạng thái sẵn sàng trước khi mở menu. GREEN với cùng bản chạy có độ trễ. Chạy thêm suite hoàn tác gốc và browser mobile.
3. Chạy `pnpm typecheck && pnpm lint && pnpm test && pnpm build && git diff --check`, kiểm diff toàn PR rồi mở vào `dev`.

## Kết quả kiểm thử

- RED tại `c69a24a`. Bản chạy tạm giữ GET dự án 850 ms ở 390 px. Menu đã mở khi dự án còn tải, nút Dàn cảnh bị khóa rồi rời DOM khi thanh lưu nhận menu. Playwright timeout 10 giây. Cả 320 px và 1440 px qua.
- GREEN trên Chrome với SQLite QA mới. Với cùng độ trễ 850 ms, cả hai lần nạp dự án ở 390 px đều ghi nhận menu đang đóng trước khi phản hồi GET được trả. Suite có độ trễ và suite gốc đều qua ở 320×900, 390×900 và 1440×900.
- Kiểm tra trước PR qua typecheck, lint, 31 bộ test frontend, build production và kiểm tra diff. Bộ browser mobile qua 46/46 ca ở 320 px và 390 px.

# Fix · Thu gọn tiến trình Dàn cảnh đã hoàn tất

- Mục P3 số 5 của đợt rà soát Workspace. Theo dõi tại [issue #242](https://github.com/thomasMinh1995/firstframe-ai/issues/242).
- Nhánh `fix/desktop-outline-progress-collapse` từ `origin/dev` tại `c69a24ac1e8527ae9492e19d16a77306d94c744c`. Một PR độc lập vào `dev`, dự kiến 120–200 dòng thêm và xóa, tối đa 499. Dùng [mẫu thân PR](pr-1-body.md).

## Phạm vi và nghiệm thu

1. Ở 1440×900, thu mặc định **Tiến trình · Dàn cảnh** khi các bước đã có kết quả và lượt xử lý liên quan đã hoàn tất. Cảnh đầu tiên xuất hiện trong vùng nhìn thấy và danh sách lên sớm hơn.
2. Mở lại bằng Enter trên tiêu đề tiến trình và đọc đủ ba trạng thái. Trên desktop, giữ tiến trình mở khi còn thiếu dữ liệu, đang xử lý hoặc có lỗi.
3. Kiểm lại mặc định và thao tác mở trên 320×900, 390×900. Ưu tiên danh sách cảnh theo [DESIGN.md](../../../DESIGN.md).

## Trình tự và cách kiểm

1. Thêm `node tests/outline-progress-collapse.browser.cjs` vào suite context. Dùng Chrome, fixture `ui_workspace_fixture.py` và SQLite tạm. RED tại commit nền vì cả ba bước đã có nhưng tiến trình vẫn tự mở ở 1440×900.
2. Áp dụng điều kiện thu mặc định chỉ cho tiến trình Dàn cảnh đã hoàn tất. GREEN với cùng ca, kiểm mở lại bằng bàn phím, vị trí cảnh đầu và trạng thái còn thiếu, đang chạy, lỗi.
3. Chạy `pnpm typecheck && pnpm lint && pnpm test && pnpm build && git diff --check`, suite browser context và browser mobile. Kiểm diff toàn PR rồi mở vào `dev`.

## Kết quả kiểm thử

- Ca gợi ý ở desktop tái hiện khoảng chờ phản hồi sau khi phần chuẩn bị báo xong. Điều kiện thu gọn dùng cả trạng thái kết thúc và lỗi của lượt xử lý.

- RED tại `c69a24a` với `node tests/outline-progress-collapse.browser.cjs`. Ở 1440×900, cả ba bước có trạng thái đã có và tiến trình vẫn mở. Hai chiều rộng mobile đã thu mặc định.
- GREEN trên Chrome và SQLite QA mới. Ở 1440×900, cảnh đầu nằm trong viewport và danh sách lên sớm 202 px so với khi mở tiến trình. Enter mở và thu lại được ở cả ba kích thước. Desktop vẫn mở tiến trình với dữ liệu còn thiếu, yêu cầu đang chờ và phản hồi 503 mô phỏng.
- Kiểm tra trước PR qua typecheck, lint, 31 bộ test frontend, build production và kiểm tra diff. Suite browser context và 46/46 ca browser mobile đều qua.
- Suite Hoàn tác gốc gặp lại timeout 390 px trên nền dev ở lượt đầu. Chạy lại bộ gốc và chạy riêng bộ có bước chờ từ [PR #241](https://github.com/thomasMinh1995/firstframe-ai/pull/241) đều qua ở cả ba kích thước trên build này.

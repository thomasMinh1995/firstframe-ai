# Fix · Giữ tiến độ tạo Story plan khi đổi bước

- Mục P1 của đợt rà soát Workspace theo DESIGN.md. Theo dõi tại [issue #198](https://github.com/thomasMinh1995/firstframe-ai/issues/198).
- Nhánh `fix/story-plan-progress-navigation`. Base `dev` tại `32a5bc8c7967e5c5fc205ad1e50e40693c2fe0dd`. Một PR độc lập, dự kiến 170–240 dòng thêm và xóa, tối đa 499. Dùng [mẫu thân PR](pr-1-body.md).

## Nghiệm thu

1. Khi tạo Story plan lần đầu hoặc tạo đề xuất, thanh lưu ghim hiện **Đang tạo Story plan** và **Xem tiến độ** ở các bước có thể mở. Trạng thái lưu dự án vẫn có nhãn riêng.
2. Khi đích chuyển bước đang khóa sửa, mobile giữ tiêu điểm ở **Đổi bước** với tên bước vừa chọn, desktop giữ tiêu điểm ở nút bước đó. **Xem tiến độ** mở đúng lượt hiện tại, đưa tiêu điểm đến bảng tiến độ dưới thanh ghim và hoạt động cả trước khi bản Story plan đầu tiên có thể mở từ menu.
3. Giữ khóa sửa, việc đọc sớm, trạng thái lỗi và thứ tự nội dung trước tiến trình đã hoàn tất. Điều hướng chỉ dùng dữ liệu đã nhận, không gửi thêm yêu cầu AI hoặc ghi dự án.

## Trình tự và cách kiểm

1. Thêm `node tests/story-plan-progress-navigation.browser.cjs` vào bộ browser dùng `ui_workspace_fixture.py` với SQLite tạm. Giữ lượt AI chờ ở bước planning, đổi bước bằng bàn phím và kiểm trạng thái cùng tiêu điểm ở 320×900, 390×900, 1440×900. RED trên code dev vì thanh lưu thiếu trạng thái/lối mở và mobile mất tiêu điểm.
2. Dùng trạng thái của lượt plan và bảng tiến độ đang có. Thêm đường mở bảng vào thanh lưu và đích tiêu điểm dự phòng khi vùng được chọn đang khóa.
3. GREEN với cùng ca browser sau sửa. Xác nhận chỉ có một POST tạo plan và không có yêu cầu ghi phát sinh khi đổi bước hoặc mở tiến độ.
4. Chạy suite mobile, suite browser liên quan và `pnpm typecheck && pnpm lint && pnpm test && pnpm build && git diff --check`. Đối chiếu diff đầy đủ rồi mở PR vào `dev`.

## Kết quả kiểm thử

- RED tại `32a5bc8` với `node tests/story-plan-progress-navigation.browser.cjs`. Cả ba độ rộng thiếu trạng thái và nút mở tiến độ khi chuyển về Chất liệu. Tiêu điểm rơi khỏi điều hướng ở 320 và 390 px.
- GREEN với bản production, Chrome và SQLite tạm. Cả ba độ rộng giữ tiêu điểm nhìn thấy được khi đổi bước và mở lại bảng tiến độ. Xác nhận một POST tạo plan duy nhất. Nếu đang đứng ở nút Xem tiến độ khi lượt kết thúc, tiêu điểm về trạng thái lưu.
- Ca mới chạy cùng `node tests/screenplay-context.browser.cjs` trong job browser hiện có, và có thể chạy riêng. Bộ context và onboarding đều qua.
- Bộ mobile qua 46/46 ca. Typecheck, lint, 31 bộ test frontend, build production và kiểm tra khoảng trắng trong diff đều qua.

# Hướng dẫn sử dụng khi xem lượt nháp dở

Bản sửa UX giai đoạn 1 cho [issue #599](https://github.com/thomasMinh1995/firstframe-ai/issues/599).
Một [PR độc lập](pr-1-body.md) từ `fix/guide-draft-resume` vào `dev` sau #570 và #579.
Nền `origin/dev` là `180612ad270b23ba7fbde9b9127646e7fa4bdf8e`. Dự kiến 180–320 dòng thêm và xóa, tối đa 499.

## Luồng và tiêu chí nghiệm thu

Dùng Vải đầu mùa trong README và fixture tour dùng chung trong `frontend/tests/guide-draft-run-browser-helpers.cjs`.
Từ Bot mở tour, sang Chất liệu, chọn Thực hành rồi Xem lượt tạo chưa hoàn tất.
Giữ bố cục, màu, viền tiêu điểm và cỡ nút theo DESIGN.md. Dùng phản hồi bằng chữ theo mẫu beUI để phân biệt mở và tạo.

1. Lúc tải, thông báo đang mở lượt đã lưu bằng tiếng Việt và Anh, khóa tiếp tục hướng dẫn. Khi tạo mới vẫn báo khởi động tạo nháp. Nếu lỗi, giữ nội dung và cho phép thử lại.
2. Khi mở được, người viết thấy lời nhắc, Tiếp tục hướng dẫn và tiêu đề Tạo bản nháp ngay dưới các thanh cố định. Tiêu điểm đến đúng bảng. Khi mở trực tiếp cũng đọc được tiêu đề. Màn thấp còn chỗ cho nội dung.
3. Tiếp tục hướng dẫn về đúng bước Chất liệu của dự án, giữ điều kiện thực hành. Bỏ qua đóng lời nhắc. Không đổi quy tắc lưu, gửi yêu cầu tạo, gọi mô hình hay sửa nội dung khi chỉ xem lượt có sẵn.

## Thứ tự triển khai và xác minh

- Dùng worktree sạch và API giả lập, tắt dotenv. Kiểm fixture SQLite tạm cho bộ mobile. Không dùng dữ liệu staging.
- Thêm kiểm thử rồi chạy `node tests/onboarding-seven-steps.browser.cjs` trên build gốc bật hai ngôn ngữ. Kỳ vọng bắt được lời nhắc và nút ngoài màn hình, tiêu đề tiếng Anh bị che, thông báo sai khi giữ phản hồi mở lượt.
- Sửa luồng hiển thị và cuộn. Chạy lại đúng các kiểm thử, đo vùng bấm và tiêu điểm trước khi cuộn. Kiểm Chrome 320 × 568, 390 × 844, desktop và màn thấp, thao tác bằng bàn phím và tương phản.
- Từ frontend chạy `pnpm typecheck && pnpm lint && pnpm test && pnpm build && git diff --check`. Kiểm Bot, tour, hai cấu hình ngôn ngữ và `pnpm test:browser:screenplay-mobile`.
- Soát diff so với origin/dev, mở PR nháp, tự review và theo dõi đủ các check trên SHA mới nhất.

## Kết quả kiểm thử

- Chạy `node tests/onboarding-seven-steps.browser.cjs` trên bản gốc. Cả 41 ca con cũ đạt và 6 ca mới thất bại đúng kỳ vọng. Lần chạy riêng loại trừ một lần quá thời gian ở 1440 px. Đợi tiêu điểm của bước 2 trước khi bấm Thực hành. Không đổi kỳ vọng cũ.
- Chạy `node tests/ui-language.browser.cjs` trên cùng bản gốc. Ở 320 × 568 và 390 × 844, tiêu đề Create draft tại y=107–129 bị thanh lưu che hoàn toàn. GET chi tiết hiện nhầm thông báo khởi động tạo nháp ở cả hai ngôn ngữ.
- Đồng bộ fast-forward đến `4db8fedb998b4f575a1c907292b232287bad2fe4` sau #600. Hai SHA có cùng cây frontend `5a51f7d5`. Giữ nguyên nội dung tác giả và luồng khởi tạo nháp mới.
- Sau sửa, ở 320 × 568, lời nhắc tiếng Việt chuyển từ y=−314…−254 đến 120–158. Tiếp tục hướng dẫn chuyển từ y=−238…−194 đến 162–206. Tiêu đề tiếng Anh nằm tại y=262–284. Khi tải, lời nhắc nêu đúng thao tác mở lại và nút tiếp tục bị khóa.
- Chrome 159, giảm chuyển động, 320 × 568, 390 × 844, 1470 × 780, 568 × 320 và 320 × 260, hai ngôn ngữ. Đo 15 điểm mỗi vùng, đủ cả lời nhắc, hai nút và tiêu đề trước khi cuộn ở 10/10 tổ hợp. Không tràn ngang.
- Từ nút trợ giúp dùng Space, Tab, Shift+Tab, Enter qua tour và mở lượt. Tiêu điểm tới bảng nháp. Shift+Tab qua Bỏ qua đến Tiếp tục hướng dẫn, Enter về đúng bước 2/7, Escape đóng và trả tiêu điểm về tiêu đề Workspace. Tương phản lời nhắc 5,95∶1, nút chính 9,84∶1, tiêu đề 15,08∶1 và viền tiêu điểm tối thiểu 5,66∶1.
- Kiểm riêng 14 ca Việt và Anh với API mô phỏng. Xem nháp chỉ GET. Tạo mới gửi đúng một POST tới fixture. Đã kiểm lỗi 503 rồi thử lại, đổi dự án, tải lại, mở từ điều hướng hoặc Bot và bỏ qua tour.

## Kiểm trước PR

- Worktree riêng, chỉ có `backend/.env.example`. Dùng `npm ci --offline` theo package-lock. Đổi tên tệp hỗ trợ Playwright theo quy ước browser-helpers sau khi trình chạy unit nhận nhầm tệp. Chạy lại trọn chuỗi frontend, 44 bộ kiểm thử qua. Loại hai tệp do Next tự cập nhật khỏi diff.
- Tour 48/48 và Bot đạt trên cả hai bản dựng bật và tắt bộ chọn ngôn ngữ. Chạy thêm `node tests/ui-language.browser.cjs` và `--disabled`.
- `pnpm test:browser:screenplay-mobile` đạt 52/52. Đã xác minh `backend/tests/ui_workspace_fixture.py` trỏ đến thư mục tạm chứa seed và SQLite mới. Các bộ `draft-reader-content-first`, `draft-reader-screenplay-typography` và `mobile-workspace-project-context` qua ở 320, 390 và 1440 px.
- Trên bản dựng Google, chạy `node tests/authentication.browser.cjs` rồi dùng cùng Firebase mô phỏng trong bản sao fixture để kiểm tour sau đăng nhập. Đạt 48/48 và 8 ca mở lượt trực tiếp hoặc từ tour. Không dùng tài khoản thật.
- 4/4 ca chạm trên điện thoại mô phỏng 320 × 568 và 390 × 844, Việt và Anh. Lượt nháp lỗi khóa Tiếp tục. Tiếp tục hướng dẫn vẫn bấm được và trở lại Chất liệu. Đọc nhãn của nút lượt nháp trước khi mở lại hộp thoại.
- Trước khi mở PR, soát toàn bộ diff bằng `git diff --check origin/dev...HEAD` và `git diff --numstat origin/dev...HEAD`. 9 tệp, +198/−31 dòng, tổng 229. Tự review PR nháp và kiểm CI trên đúng SHA sau khi đẩy.

## Review lại [PR #602](https://github.com/thomasMinh1995/firstframe-ai/pull/602)

- Đã đồng bộ theo `dev` tại `fa60c674efc4fdc607d1e56220724eeb41c40807`. Cả [CI của dev](https://github.com/thomasMinh1995/firstframe-ai/actions/runs/50316565798/job/155208071850) và [CI của PR tại 316d763](https://github.com/thomasMinh1995/firstframe-ai/actions/runs/50316992698/job/155209544330) đều hết thời gian chờ nút Dàn cảnh khi chạy `node tests/ui-language.browser.cjs`.
- Sau Escape, trình soạn trả tiêu điểm về nút Sửa ở khung hình tiếp theo. Nếu bài kiểm mở điều hướng quá sớm, Enter có thể mở lại ô sửa. Đợi chính nút Sửa của thẻ vừa đóng nhận tiêu điểm trước khi chuyển bước. Giữ nguyên các phím và kỳ vọng cũ.
- Đã mô phỏng trường hợp tiêu điểm trả về giữa lúc chọn nút điều hướng và nhấn Enter trên Chrome. Trước sửa, cả 320 và 390 px đều mở lại ô sửa rồi hết thời gian chờ Dàn cảnh. Sau sửa, cả hai đều chuyển bước được. Bộ song ngữ nguyên bản kèm điều kiện đợi tiêu điểm đạt ở 320, 390 và 1440 px. Sau review, tổng thay đổi là 9 tệp, +207/−31 dòng, tổng 238.

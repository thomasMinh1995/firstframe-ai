# Hướng dẫn sử dụng · Thực hành và đổi dự án

[Issue #562](https://github.com/thomasMinh1995/firstframe-ai/issues/562) · `fix/guide-practice` → `dev`. Nhánh sửa khởi tạo từ `2945595b0af9ae4b99b7fe20cabb02a8dc4fd9fe`.
Một PR sửa frontend độc lập sau #525, dự kiến 320–460 dòng thêm và xóa, tối đa 499. Xem [mẫu PR](pr-1-body.md).

## Nghiệm thu

1. Từ bước Dự án mới sang Chất liệu, thu gọn bộ chọn dự án trước khi đặt tiêu điểm. Nút của lượt nháp dở phải nhận được thao tác ở cả tâm và mép, kể cả ở 320 × 568, 360 × 600, 320 × 640 và 375 × 667. Giữ vùng lưu ở bước 7.
2. Đặt lời nhắc thực hành cùng thanh lưu trên màn hình thường, chỉ ghim lời nhắc trên màn hình thấp để vẫn đọc được khi trang cuộn tới nội dung. Đang thiếu dữ liệu thì giải thích điều kiện và khóa tiếp tục. Khi xử lý, có lỗi, tải lại hay đủ điều kiện vẫn giữ quy tắc hiện tại. Không che ô nhập hoặc nút cần bấm. Màn thấp phải còn chỗ thao tác.
3. Chưa chọn dự án vẫn có hướng dẫn tạo mới. Khi mở hoặc đổi dự án, đợi dữ liệu lượt nháp của đúng dự án trước khi gợi ý. Nếu tải lỗi, nêu rõ và cho thử lại. Bỏ kết quả về muộn của dự án cũ. Không sửa nội dung, chạy AI hay tạo lượt nháp từ hướng dẫn.
4. Giữ nhãn tiếng Việt và Anh, màu, nút và viền tiêu điểm theo DESIGN.md. Dùng Vải đầu mùa từ `frontend/app/sampleProject.ts` và dữ liệu QA của tour. Kiểm Tab, Shift+Tab, Enter, Space, Escape và tương phản thực tế.

## Thứ tự và kiểm tra

- Viết hồi quy trước. Chạy `node tests/onboarding-seven-steps.browser.cjs` trên build production của SHA nền. Kỳ vọng đỏ khi thanh cố định che nút, lời nhắc ở ngoài màn hình hoặc Bot mời làm rõ trước khi tải xong lượt dở. Chạy lại cùng kỳ vọng sau sửa.
- Checkout cách ly, tắt dotenv, API và đăng nhập giả lập. Với bộ kiểm thử mobile dùng fixture Workspace, xác minh SQLite tạm và provider giả.
- Từ frontend chạy `pnpm typecheck && pnpm lint && pnpm test && pnpm build && git diff --check`. Kiểm thêm Bot, tour, đổi ngôn ngữ, desktop và mobile 320/390 px. Soát diff với `origin/dev`, tự review PR nháp và theo dõi mọi check.

## Kết quả thực hiện

- Bản đối chứng đầu tiên `2945595` bắt được cả 14 ca mới. Trên `f5dc6bb` sau #561 và #564, cả 20 ca mở rộng tái hiện lỗi. Giữ thông báo lỗi và định dạng thời gian song ngữ khi cập nhật tới `3eb2c1d60cd2bed237c4cdcd80d5181b5c369346` của #566.
- Đối chứng cuối dùng mã ứng dụng từ `git archive 3eb2c1d` và cùng file test với nhánh sửa. Chạy `node tests/onboarding-seven-steps.browser.cjs` trên hai build production. Trước sửa, 27/41 ca con thất bại đúng kỳ vọng, gồm 21 ca mới và 6 ca được bổ sung kiểm tra vùng hiển thị. Sau sửa, cả 41 ca con và bài tổng đều qua.
- Ở 320 × 568, thanh lưu cũ cao 323 px che nút từ y=261 đến 307. Sau sửa, nút ở y=357–403, lời nhắc ở y=100–138 và nút tiếp tục ở y=142–186. Ở 390 × 844 bước 3, lời nhắc từ ngoài màn hình y=−324…−284 vào y=100–119. Đo 15 điểm trên mỗi vùng trước khi người dùng cuộn.
- Tại 320 × 260, lời nhắc vẫn ghim, ô nhập ý tưởng nằm trọn ở y=115–245 và nút tạo khung ở y=159–203 trong hai lượt thực hành tương ứng. Có kiểm thêm 568 × 320. Giữ nguyên các kiểm tra vùng sáng bước 7.
- Khi giữ phản hồi GET danh sách lượt nháp, Bot và bước 2 hiện trạng thái chờ. Thử thành công, lỗi 503 rồi thử lại và phản hồi cũ sau khi đổi dự án. Các ca chỉ xem hướng dẫn giữ dữ liệu và chỉ phát sinh GET.
- Chrome 159, giảm chuyển động, bàn phím ở 320 × 568, 390 × 844 và 1470 × 780. Dùng Tab, Shift+Tab, Enter, Space và Escape. Đóng Bot trả tiêu điểm về nút trợ giúp. Kiểm thêm lời nhắc, ô nhập và tiêu điểm ở các bước 2–5.
- Tương phản thực đo trên nền hiển thị đạt 5,95:1 cho lời nhắc, 9,84:1 cho nút chính, 4,90:1 khi khóa và ít nhất 5,66:1 cho viền tiêu điểm đã đo. Tái sử dụng các biến màu của Workspace.

## Kiểm tra trước PR

- Worktree sạch, `npm ci --offline` theo lockfile, tắt dotenv. Chạy `pnpm typecheck && pnpm lint && pnpm test && pnpm build && git diff --check` trong frontend. Qua 43 bộ test sau khi tích hợp #578. Đã sửa phụ thuộc hook mà lint phát hiện và bổ sung kiểu hiển thị cho fixture cuộn, giữ nguyên các kỳ vọng cũ.
- Chrome với API giả lập, chạy các file `tests/{onboarding-seven-steps,contextual-guide,saved-library,feedback-target-reading}.browser.cjs` bằng Node. Chạy thêm tour, Bot và `node tests/ui-language.browser.cjs` trên build bật `NEXT_PUBLIC_ENABLE_UI_LANGUAGE`.
- `pnpm test:browser:screenplay-mobile` qua 52/52 ca. Xác minh `backend/tests/ui_workspace_fixture.py` dùng SQLite tạm, đăng nhập local và provider giả.
- Bản thử riêng dùng Firebase mô phỏng của `tests/authentication.browser.cjs`. Kiểm thử đăng nhập và 42/42 kiểm tra tour đều qua. Ca tải lại cần bật tùy chọn nhớ tài khoản trong fixture để giữ phiên giữa hai lượt tải. Không dùng tài khoản Google thật.
- `git diff --check origin/dev...HEAD` và `git diff --numstat origin/dev...HEAD` cho 14 tệp, +302/−31 dòng, tổng 333. Không có file sinh từ Next.
- Đối chiếu với `5ad7f20` của #578. Khi xử lý xung đột Workspace, giữ nhãn chọn ngôn ngữ sáng tác theo cấu hình cùng khung ghim tiến độ. Chạy lại `node tests/ui-language.browser.cjs` khi bật và thêm `--disabled` khi tắt bộ chọn. Tour đạt 42/42 ở mỗi cấu hình.
- PR nháp vào `dev`. Tự review và kiểm CI trên đúng SHA sau khi đẩy. Kiểm lại staging sau khi bản sửa được triển khai.

# Hướng dẫn sử dụng · Giữ tiêu đề nháp và thao tác cuối tour trên điện thoại

[Issue #614](https://github.com/thomasMinh1995/firstframe-ai/issues/614) · Bản sửa UX giai đoạn 1 tiếp theo #602.
Một [PR độc lập](pr-1-body.md) từ `fix/tour-mobile-layout` vào `dev`, nền ban đầu `1240d980dcf3d345cfec31f645fbf269e408e63b`.
Dự kiến thêm 145–235 dòng, xóa 5–35 dòng. Giới hạn 499 dòng thêm và xóa, gồm cả kiểm thử và tài liệu.

## Mục tiêu và phạm vi

- Từ bước 2 Chất liệu, người dùng chọn Thực hành rồi xem lượt nháp dở. Chờ tải vẫn dùng thông báo mở lượt và khóa tiếp tục. Nếu lỗi vẫn cho thử lại. Khi mở xong và xoay từ ngang sang dọc, giữ tiêu đề dưới thanh lưu và lời nhắc. Giữ tiêu điểm, dự án và lượt đã chọn. Nếu người dùng đã cuộn đọc hoặc chuyển tiêu điểm thì tôn trọng vị trí mới.
- Lúc vào bước 7 Lưu ở 320 × 568, thấy ngay Trước, Hoàn tất hướng dẫn và Bỏ qua hướng dẫn ở cả hai ngôn ngữ. Giữ hướng dẫn, hai lựa chọn khám phá và vùng sáng của thanh lưu. Tách vùng đọc khỏi các nút khi thiếu chỗ, giữ cách cuộn để truy cập mọi thao tác khi màn quá thấp.
- Dùng nội dung Vải đầu mùa trong README, fixture tour hiện có và nhãn Việt, Anh của sản phẩm. Theo DESIGN.md, dùng lại thẻ, nút và màu hiện có. Không đổi quy tắc lưu, tiến độ bảy bước, API, nội dung tác giả hay thao tác gửi yêu cầu.

## Thứ tự và kiểm chứng

1. Worktree cách ly, tắt dotenv, chỉ dùng API giả lập của tour và fixture SQLite tạm của bộ mobile. Không dùng dữ liệu staging.
2. Trước khi sửa, bổ sung kiểm thử cho hai luồng trên build gốc. Chạy `node tests/onboarding-seven-steps.browser.cjs` và bản song ngữ `node tests/ui-language.browser.cjs`. Kỳ vọng bắt được tiêu đề bị che sau xoay và hàng nút cuối khuất trước khi cuộn.
3. Sửa vị trí bảng và bố cục bước cuối, chạy lại cùng kỳ vọng. Kiểm tiêu điểm, Shift+Tab, Tab, Enter, Escape, nút hoàn tất, quay lại 2/7 và không phát sinh lệnh ghi. Kiểm 320, 360, 375, 390 px, desktop, màn rất thấp, tương phản và giảm chuyển động.
4. Từ frontend chạy `pnpm typecheck && pnpm lint && pnpm test && pnpm build && git diff --check`. Chạy Bot, tour, hai chế độ ngôn ngữ và `pnpm test:browser:screenplay-mobile`. Rà diff toàn PR, mở bản nháp vào dev, tự review và theo dõi CI.

## Bằng chứng trước sửa

- Chrome 159, `npm ci --offline`, Playwright 1.65.1 cài riêng, `PYTHON_DOTENV_DISABLED=1`. Chỉ có tệp ví dụ trong worktree. Các ca tour dùng API mô phỏng và kiểm tra không phát sinh lệnh ghi.
- Trên `1240d98`, bộ tour bắt được 4 ca con lỗi. Sau khi xoay về 320, 360 và 375 px, tiêu đề bị thanh tạm dừng che. Ở chiều rộng 390 px trên trình duyệt desktop, tiêu đề vẫn thấy. Ở bước Lưu 320 × 568, Bỏ qua hướng dẫn nằm ở 546–576 px.
- Bộ ngôn ngữ bắt được Finish tour ở 565–600 px, dưới mép thẻ 552 px. Đo trước khi bấm nút hoặc chuyển tiêu điểm để tránh trình duyệt tự cuộn. Các ca xoay tiếng Anh cũng lỗi ở 320, 360 và 375 px.
- Sau lần sửa đầu, mô phỏng điện thoại với `isMobile` và `hasTouch` làm lộ thêm hành vi tự cuộn của Chrome khi đổi chiều. Cả 8 ca xoay ở 320, 360, 375 và 390 px, Việt và Anh, đều bị che. Bổ sung ca này vào hai bộ kiểm thử.
- Fast-forward đến `93d7fc7059d2e75e5cdda21bf6051f580c29a57c` sau #616. Cả hai bản dev cùng cây frontend `b2679fe4`.

## Cách sửa và kiểm tra

- Khi tạm dừng ở Chất liệu, theo dõi kích thước của thanh điều khiển và lời nhắc. Nếu bảng nháp còn tiêu điểm, dùng lại phép tính vùng nhìn của Workspace. Khi người đọc cuộn ở cùng chiều rộng, ngừng căn lại. Không lấy lại tiêu điểm khi người đọc đã sang điều khiển khác.
- Ở Lưu, giữ các nút cuối và số bước ngoài phần đọc có thể cuộn, cho toàn thẻ cuộn ở màn thấp. Giữ nguyên nhãn và nội dung. Tại 320 × 568 cả hai ngôn ngữ, Hoàn tất hướng dẫn ở 459–503 px, cao 44 px. Cả hai nút khám phá và Bỏ qua đều hiện đủ.
- Trên bản Google dùng Firebase mô phỏng của `authentication.browser.cjs`, 16/16 ca chạm đạt. Mỗi ngôn ngữ thử xoay 568 × 320, 640 × 360, 667 × 375, 844 × 390 sang dọc rồi tiếp tục về bước 2/7, và chạm hoàn tất ở cả bốn kích thước dọc. Không sử dụng tài khoản thật.
- Kiểm màu chữ và viền trên nền của thẻ và lời nhắc. Nút chính 9,84∶1, nút phụ 8,48∶1, chữ phụ 6,80∶1 trên giấy và 5,95∶1 trên lời nhắc, viền tiêu điểm tối thiểu 5,66∶1.
- Bản nền `93d7fc7` cùng thay đổi của PR đã qua chuỗi typecheck, lint, 46 bộ kiểm thử frontend, build và kiểm tra diff. Trên Chrome 159, `node tests/onboarding-seven-steps.browser.cjs` đạt 55/55, `node tests/contextual-guide.browser.cjs` đạt ở 320, 390, 1280 px. Cả `node tests/ui-language.browser.cjs`, chế độ `--disabled` và `node tests/authentication.browser.cjs` đều đạt.
- Chạy `pnpm test:browser:screenplay-mobile` đạt 52/52 ca với SQLite riêng và dịch vụ mô phỏng. Đặt `FIRSTFRAME_QA_DIRECTORY` theo thư mục mà fixture in ra khi khởi động. Bản sao kiểm thử đổi cổng 3034/8034 thành 3137/8137 để tránh đụng phiên khác. Hai bản kiểm tra ngôn ngữ và đăng nhập giả dùng cổng 3347 và 3349.
- Kiểm bàn phím ở 320 × 568, 390 × 844, 1280 × 720 và hai màn thấp 320 × 260, 568 × 320. Tab qua nút đóng, hai nút khám phá, Trước, Hoàn tất, Bỏ qua. Shift+Tab và Enter hoàn tất rồi trả tiêu điểm về trạng thái lưu. Mỗi nút có viền tiêu điểm, đến được khi màn thấp. Mở nháp, tiếp tục về Chất liệu và nhấn Escape đều được. Thử xoay liên tiếp, cuộn đọc hoặc chọn lượt nháp trước khi xoay ở cả hai ngôn ngữ.
- Phạm vi kiểm thử là trình duyệt máy tính với các kích thước màn hình và chế độ cảm ứng mô phỏng. Chưa chạy trên điện thoại vật lý hoặc triển khai lên staging.

## Tự review [PR #617](https://github.com/thomasMinh1995/firstframe-ai/pull/617)

- Đối chiếu toàn bộ diff trên GitHub với worktree và kiểm tra các nhận xét review. Bản đầu `fd10c7d5ad914fde67e1a406de1e0e8ddf73a919` qua [ba job Checks](https://github.com/thomasMinh1995/firstframe-ai/actions/runs/50335233113) và [kiểm thử mobile](https://github.com/thomasMinh1995/firstframe-ai/actions/runs/50335234231).
- Khi tăng cỡ chữ gốc lên 200% ở 320 × 568, hai bộ tour và ngôn ngữ trên bản đầu đều bắt được nút Hoàn tất nằm dưới thẻ. Tiếng Việt ở 617–701 px, tiếng Anh ở 668–719 px. Đây là một trường hợp của lỗi thứ hai.
- Đưa cả tiêu đề và mô tả vào vùng đọc để có thể cuộn bằng bàn phím. Đặt lại vị trí đọc khi đổi bước. Đã kiểm tra nút Trước về 6/7, hai mục Khám phá rồi tiếp tục ở 7/7 và Bỏ qua trở về tiêu đề Workspace, không ghi dữ liệu.
- Sau sửa đạt 30/30 tổ hợp ở 320 × 568, 360 × 640, 390 × 844 với cỡ chữ gốc lần lượt 100%, 112,5%, 125%, 150%, 200% trên cả hai ngôn ngữ. Cả ba nút cuối hiện ngay, thẻ không tràn ngang. Ở 200% dùng End và Home để đọc hết phần hướng dẫn. Đã kiểm lại tiêu đề và thao tác trên thẻ khi tắt phần chọn ngôn ngữ.
- `dev` tại `8d06dde` sau #619 giữ nguyên cây frontend của nền đã kiểm. Xem [các commit của PR](https://github.com/thomasMinh1995/firstframe-ai/pull/617/commits) và [kết quả CI theo SHA](https://github.com/thomasMinh1995/firstframe-ai/pull/617/checks).

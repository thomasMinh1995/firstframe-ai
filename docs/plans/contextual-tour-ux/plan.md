# Hướng dẫn sử dụng giai đoạn 1 · sửa trải nghiệm tour

[Issue #518](https://github.com/thomasMinh1995/firstframe-ai/issues/518) · `fix/contextual-tour-ux` → `dev` · nền ban đầu `d48142e2b1c8f72a9e6d7eb1f48b4e26e240726a`.
Một PR độc lập, tối đa 499 dòng thêm và xóa. Giữ nguyên bảy bước, dữ liệu dự án và quyền chủ động của tác giả.

## Rà soát trước squash

- `dev` tại `5b855918f13bf1fe0c859063c2cf75b809dfd72f` đã nhận #539, xung đột trong OnboardingTour và Workspace. Giữ bản dịch, thao tác đúng theo dự án và toàn bộ cách tính vùng lưu. Không đổi ngôn ngữ sáng tác.
- Kiểm tra thêm `node tests/ui-language.browser.cjs` khi bật `NEXT_PUBLIC_ENABLE_UI_LANGUAGE=true`. Đỏ nếu bước 2 mời làm rõ lại sau khi có kết quả hoặc thông báo không theo tiếng giao diện. Xanh khi đổi tiếng và tải lại giữ đúng bước, đúng ngôn ngữ sáng tác, không gửi thêm yêu cầu ghi.

## Thứ tự và tiêu chí nghiệm thu

1. Dùng nhãn thao tác thật từ Workspace và trạng thái lượt tạo nháp. Bước 2 hướng dẫn nhập khi trống, làm rõ khi có ý tưởng mới hoặc nguồn đổi, xem lại khi đã phân tích và mở lượt đang dở khi bị chặn.
2. Đặt lý do cạnh nút Tiếp tục hướng dẫn. Phân biệt chưa tạo dự án, cần làm rõ, cần tạo hoặc nhận khung, đang xử lý, lỗi và đủ điều kiện. Sau khi tải lại, cho xem lại bước còn thiếu và giữ nguyên điều kiện chuyển bước. Không tự lưu, nhận đề xuất hoặc chạy AI.
3. Khi tới Lưu, thu gọn bộ chọn dự án đã mở ở bước 1. Giữ trạng thái lưu và Tùy chọn bản lưu trong vùng sáng, ngoài thẻ hướng dẫn. Nếu màn quá thấp vẫn đọc, cuộn, đóng và hoàn tất được.
4. Dùng tên bước, thẻ, thông báo và màu hiện có trong DESIGN.md. Dữ liệu mẫu từ Vải đầu mùa trong frontend/app/sampleProject.ts. Kiểm bàn phím, tương phản chữ, nút và tiêu điểm trên nền thật.

## Cách kiểm

- Trước và sau sửa chạy cùng các ca hồi quy trong `node tests/onboarding-seven-steps.browser.cjs` trên bản build production với API giả lập. Đỏ khi sai nhãn, lời nhắc không giải thích nút khóa hoặc thẻ che nơi lưu. Xanh khi cả ba nhóm đạt ở 1470 × 780, 390 × 844 và 320 px.
- Checkout sạch, tắt dotenv, xác minh SQLite tạm cho fixture, dùng provider giả. Chạy suite Bot ngữ cảnh, kiểm thử kịch bản mobile và các ca liên quan.
- Từ frontend chạy `pnpm typecheck && pnpm lint && pnpm test && pnpm build && git diff --check`. Đối chiếu toàn bộ diff với origin/dev, tự review PR nháp và theo dõi CI.

## Kiểm chứng và tự review [PR #525](https://github.com/thomasMinh1995/firstframe-ai/pull/525)

- Đỏ trên `e4187829c2fea9c6d5f6162dd32c66195cb7ef18` rồi đối chiếu sau #520 và #523. Chạy `node tests/onboarding-seven-steps.browser.cjs` trên `46aa24f0b51c9622b3464e41f099643c21d76eb5` (frontend giống `d48142e`) với bộ kiểm cuối. Trong 20 ca, 4 ca đi đủ tour đạt và 16 ca trượt. Chất liệu mời bấm nút không có, Thực hành không nêu điều kiện tiếp tục, bộ chọn dự án còn mở hoặc vùng lưu không được làm nổi bật.
- [CI trên `3a185fe`](https://github.com/thomasMinh1995/firstframe-ai/actions/runs/50210962739/job/154855085330) trượt ở 320 × 260. Tái hiện bằng cách giãn chữ để nhãn xuống dòng. Lúc chỉ còn 100 px, ngưỡng cố định 128 px khiến thẻ che vùng lưu. Đo lại tiêu đề và nút đóng theo bề rộng thực, cho cuộn phần còn lại. Giữ ca gốc và thêm ca nhãn xuống dòng.
- Xanh trên nhánh sửa với cùng lệnh, 20/20 ca và nhóm cha đều đạt. Kiểm tra cả dự án có câu hỏi, lượt dở, chờ AI và lỗi. Khi lỗi, giữ dữ liệu, báo lỗi ở Workspace và cho xem lại đúng bước để thử lại. Khi thành công, nêu tên bước sẽ tới. Xem tour không ghi dự án hay gọi AI. Khi sửa ý tưởng ở 390 và 1470 px, nhãn đổi đúng, chỉ có một lần tự lưu nội dung vừa sửa và bản thảo vẫn nguyên vẹn.
- Chrome với Google và API giả lập, dùng thêm mẫu Lá thư từ fixture đăng nhập. Ở 1470 × 780, 1470 × 960, 390 × 844, 320 × 640 và 320 × 260, vùng sáng bước 7 chứa trạng thái và tùy chọn lưu. Không bị thẻ che hoặc tràn ngang, kể cả khi bật bộ chọn ngôn ngữ. Ở 390 × 844 trước sửa, thẻ che cả hai điều khiển.
- Đi từ Bot tới bước 7 bằng Tab, Shift+Tab, Enter và Space. Thứ tự đúng, viền rõ, đóng bằng Escape, hoàn tất trả tiêu điểm về trạng thái lưu. Tương phản trên nền thực ở 390 px đạt 5,95∶1 cho thông báo, 6,80∶1 cho hướng dẫn, 9,84∶1 cho nút chính hoạt động và ít nhất 5,66∶1 cho hai viền tiêu điểm đã đo.
- Chuỗi kiểm frontend đạt với 42 bộ test. Kiểm tra thêm Bot ngữ cảnh, thư viện, đọc góp ý, đăng nhập mô phỏng, chuyển ngôn ngữ và 52 ca kịch bản mobile. Đã kiểm thêm thao tác thử lại với lỗi chọn ngôn ngữ và giới hạn lượt gọi theo #524.
- Tích hợp bản dịch ở #539, #541 và #543 đến `e3826e20c3c7aca3f39dd91de6de4ec630a26723`. Ở `583d39c`, bộ test tiếng Anh bắt được lỗi bước 2 mời làm rõ lại sau khi đã có kết quả. Dùng cùng nhãn dịch với Workspace và kiểm tra cả lời nhắc khi tạm dừng.
- Đã chạy lại chuỗi kiểm frontend và 52/52 ca mobile. Tour đạt 21/21 khi bật và 21/21 khi tắt bộ chọn ngôn ngữ. Đổi tiếng, tải lại và tiếp tục đúng bước, giữ tiếng sáng tác và số lượt ghi. Kiểm thêm năm trạng thái lượt tạo nháp ở cả hai tiếng và đi đủ bảy bước bằng bàn phím tiếng Anh ở 320 × 260, 390 × 844 và 1470 × 780.
- [PR #525](https://github.com/thomasMinh1995/firstframe-ai/pull/525) ghi nhận SHA của nhánh sửa và commit squash khi hợp nhất. Xem [kết quả CI](https://github.com/thomasMinh1995/firstframe-ai/pull/525/checks) theo từng SHA.

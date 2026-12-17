# Làm rõ từ chất liệu tiếng Việt đến khung truyện

Loại `fix` · [#505](https://github.com/thomasMinh1995/firstframe-ai/issues/505) · một [PR](pr-1-body.md) độc lập từ `fix/clarification-language-next-step` vào `dev`. Nền `25c1ecfc1d689fc76faf6fe71046a841fd3de1d8`. Dự kiến 140–230 dòng thêm và xóa, tối đa 499.

## Mục tiêu và phạm vi

Trên staging, [Vải đầu mùa, ca V1](../../evaluations/story-mentor/cases.jsonl) ở chế độ tự nhận diện bị chặn trước khi gửi. Khi chọn tiếng Việt, kết quả có 0 câu hỏi nhưng Bước tiếp theo vẫn nhắc trả lời. Giữ nguyên ý tưởng trong [dự án mẫu](../../../frontend/app/sampleProject.ts), không thêm giới hạn hay câu trả lời. Dùng lại [thành phần Workspace](../../../DESIGN.md) và phản hồi bằng chữ theo trạng thái hiện tại. Giữ nguyên prompt, model, dữ liệu, kiểu hiển thị và quyền quyết định của tác giả.

1. Nhận diện được đoạn kể tiếng Việt có đủ bằng chứng dù ít từ nằm trong từ điển. Kiểm cả mẫu khác và Unicode tách dấu. Tôn trọng chọn tay, tiếng Anh, tên riêng và lời nhắc chọn ngôn ngữ khi chưa rõ. Không gọi AI để đoán.
2. Bước tiếp theo chỉ báo đủ thông tin với kết quả hiện hành. Trong lúc làm rõ hoặc khi thao tác thất bại, ưu tiên tiến trình hoặc lỗi. Có câu hỏi thì giữ lựa chọn trả lời hoặc để mở. Với kết quả hiện hành 0 câu, báo “Ý tưởng đã đủ rõ để tạo khung truyện.” và đưa tác giả tới thao tác kế tiếp. Điều hướng không tự tạo khung. Nếu đã có Story plan, vẫn đọc được bản đó.

## Thứ tự và cách kiểm

- Viết ca hồi quy trước cả hai thay đổi. Chạy `python -m pytest -q tests/test_language_detection.py` trong backend và `pnpm test` trong frontend trên SHA nền. Đỏ khi V1 không được nhận diện và hướng dẫn vẫn nhắc lựa chọn trống. Chạy lại cùng kỳ vọng sau khi sửa.
- Dùng SQLite tạm, tắt dotenv, dùng provider giả. Thử cả kết quả trống và có câu, lỗi cần chọn tay, tiêu điểm, phím Tab/Enter và chiều ngang trên Chrome ở 320, 390 và 1440 px. Kiểm màu chữ, nút và viền tiêu điểm. Chạy bộ browser mobile hiện có.
- Chạy pytest, `pnpm typecheck && pnpm lint && pnpm test && pnpm build && git diff --check`. Rà toàn bộ diff và số dòng từ `origin/dev`, tự review PR và đối chiếu CI trên SHA mới nhất.

## Kết quả kiểm chứng

- Trên nền `25c1ecf`, 5/32 ca nhận diện trượt. V1 bị chặn trước khi gửi. Test `workspace-tools.cjs` thấy “Xem lựa chọn trước khi tạo khung truyện” dù không có câu hỏi.
- Sau sửa, cả 32 ca đạt. Khi ít từ khớp từ điển, cần hai từ tiếng Việt có dấu khác nhau trong từ điển, dấu hiệu chữ viết tiếng Việt ở ít nhất một phần ba số từ và tiếng Việt vẫn phải chiếm ưu thế. Lặp đoạn V1 không đổi kết quả. Đoạn về Hương có dấu được nhận diện, bản không dấu vẫn cần chọn tay.
- Chạy tự nhận diện trên 20 ý tưởng của Story Mentor, giữ nguyên chữ và bỏ chọn ngôn ngữ cố định trong phép đo. Từ 10 lên 19 đoạn được nhận diện tiếng Việt. N6 có trích dẫn dài bằng tiếng Anh nên vẫn cần xác nhận. Phép đo này không gọi model.
- Chrome 320, 390 và 1440 × 900 px với provider giả, SQLite tạm, API và web chạy cổng riêng 8155 và 3155. Từ ô nhập, Tab rồi Enter làm rõ V1 đúng một lần. Khi có 0 câu, Enter trên “Đến phần tạo khung truyện” rồi Tab đưa tiêu điểm tới “Tạo khung truyện”. Không phát sinh lượt tạo. Với bản có câu hỏi, vẫn có hướng dẫn trả lời hoặc để mở.
- Google giả lập ở 320 × 740 và 390 × 844 px kiểm việc mở lại bằng Tab, Shift+Tab, Enter và chạm. Vẫn đi tới bản Story plan hiện có. Bộ mobile qua 52/52 ca. Bộ chọn nhận khung truyện đầu tiên qua cả ba cỡ màn hình. Tương phản chữ hướng dẫn 6,24:1, chữ nút 9,84:1 và viền tiêu điểm 5,94:1. Nút cao 44 px trên mobile, 48 px trên desktop.
- Backend qua 4.170 test, bỏ qua 1 ca chỉ áp dụng cho phiên bản cũ. Typecheck, lint, 40 bộ test frontend, build production và kiểm diff đều đạt. Xem [thân PR](pr-1-body.md) để biết số dòng. Theo dõi review và [CI của PR #506](https://github.com/thomasMinh1995/firstframe-ai/pull/506/checks).
- Kiểm tra bổ sung ngoài CI. Bản gốc `author-led-workflow.browser.cjs` dừng do tìm một nút trong vùng nay có ba nút. Bản QA tạm dùng nhãn hiện tại, thứ tự hướng dẫn mới và tách thời điểm tự lưu. Đã đi qua luồng tới PDF, đổi chất liệu và mở lại. Không đưa thay đổi bài kiểm cũ vào PR.
- Sau khi rà [PR #506](https://github.com/thomasMinh1995/firstframe-ai/pull/506), kiểm tra thêm thông báo đầu trang. Trên `cee03bd` cả bốn check đều đạt, nhưng ở lần đầu chưa hề có lựa chọn, ứng dụng vẫn thông báo đã giữ các lựa chọn trước. Đã thêm ca Chrome cho lần đầu và lượt “Làm rõ thêm nếu cần”. Không hiện thông báo thừa ở lần đầu. Khi hỏi thêm, chỉ báo số câu mới hoặc “Không có câu hỏi mới.”

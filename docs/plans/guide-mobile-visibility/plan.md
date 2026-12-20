# Trợ lý trên màn hình nhỏ · Hướng dẫn sử dụng giai đoạn 1

[Issue #644](https://github.com/thomasMinh1995/firstframe-ai/issues/644) · [Nội dung PR](pr-1-body.md)

Một PR sửa lỗi, nhánh `fix/guide-mobile-visibility` vào `dev`. Nền `0eb20d93acd556c7b80c5b2d905d4d97b02d0422`, đã bao gồm #632. Dự kiến thêm 250–330 dòng và xóa 10–20 dòng, tối đa 499 dòng kể cả tài liệu. Không phụ thuộc PR khác. Cập nhật nền tới `a9472791172923ee8581898dac3f6653e3257c2f` trước khi mở PR.

## Mục tiêu và phạm vi

- Sau khi đăng nhập Google, mở Trợ lý ở Dàn cảnh trên dự án đã có kịch bản và PDF. Ở 568 × 320 phải thấy đủ Sang Viết & sửa, Xem tour 7 bước và viền khi dùng Tab. Ở 320 × 568 phải đọc trọn Tải lại PDF ở đâu? và câu trả lời khi mở bằng phím, chuột hoặc chạm.
- Dùng nội dung của `guideCopy.ts`, `guideRules.ts` và dự án Lá thư trong `docs/evaluations/m3-scene-review-qwen7b-2026-10-27/inputs.json`. Giả lập bản PDF đã lưu theo mẫu của `saved-library.browser.cjs`. Đối chiếu Vải đầu mùa từ README trong kiểm thử Bot hiện có.
- Giữ bảng hướng dẫn tại chỗ, điều khiển gốc, thứ tự đọc, nhãn và màu Indigo & Peach của DESIGN.md. Chỉ dịch vùng nhìn vừa đủ khi mở. Không thêm hiệu ứng. Giữ vị trí khi người đọc tự cuộn.
- Khi chưa có dự án, đang tải, lưu lỗi hoặc có thể tiếp tục, giữ gợi ý và điều kiện kích hoạt nút hiện có. Trả tiêu điểm về dấu hỏi khi đóng. Không sửa dữ liệu, dịch vụ, điều hướng tour, cơ chế lưu hay xác thực.

## Trình tự và tiêu chí

1. Tạo worktree sạch từ origin/dev, kiểm tên tệp môi trường, tắt dotenv. Dùng Chrome và Playwright theo CI, Google và API dự án giả lập, SQLite tạm riêng khi chạy luồng mobile.
2. Trước khi sửa giao diện, chạy `node tests/authentication.browser.cjs` ở bản build Google bật ngôn ngữ. Kỳ vọng đỏ vì hai nút và dòng cuối câu trả lời vượt đáy màn hình ở hai cỡ trên. Đo trước thao tác có thể tự cuộn.
3. Sửa hành vi của Trợ lý rồi chạy lại cùng kiểm thử. Xanh khi thấy đủ cả hai nút, viền bàn phím, câu hỏi và nội dung. Không tràn ngang, không làm thay đổi dự án hoặc tự cuộn khi đã đủ chỗ. Kiểm cả tiếng Việt và tiếng Anh, Tab, Shift+Tab, Enter, Space, Escape, con trỏ, chạm và tương phản.
4. Kiểm 320 px, 390 px và desktop. Chạy chuỗi frontend, các bộ Bot, tour, giao diện hai ngôn ngữ, Google và mobile. Kiểm diff, mở PR nháp, tự review và theo dõi CI tới khi xanh.

## Kết quả đối chiếu

- Khi mở bảng, tiêu điểm vẫn ở nút Hướng dẫn sử dụng. Trình duyệt không tự đưa hai nút bên dưới vào khung nhìn. Khi mở một câu hỏi, khối nội dung dài ra sau khi tiêu điểm đã đặt ở tiêu đề. Viền tiêu điểm dày 3 px, cách tiêu đề câu hỏi 3 px, còn lấn vào vùng trả lời.
- Dùng lại `revealSceneInViewport` để hiện nhóm nút lúc mở, hiện điều khiển khi di chuyển bằng bàn phím và hiện cả khối câu hỏi khi mở. Nếu không đủ chỗ cho nút mở và nhóm thao tác, ưu tiên tiêu điểm bàn phím. Tách câu trả lời khỏi viền bằng khoảng cách 8 px đã có.
- Khi xoay màn hình, chỉ căn lại mục đang theo dõi nếu tiêu điểm chưa đổi và người đọc chưa cuộn đi. Gỡ các bộ lắng nghe khi đóng Bot hoặc đổi dự án. Không có hiệu ứng cuộn, màu hay gói phụ thuộc mới.
- Trước khi sửa ở `0eb20d9`, 8/12 ca của `checkGuideVisibility` lỗi đúng hai hiện tượng. Sau lượt sửa đầu, 12/12 đạt nhưng 4 ca xoay bổ sung lỗi ở cả hai ngôn ngữ. Chạy lại 16 ca trên giao diện chưa sửa của `53e42fe2f6f5c886173145ecf4685c13f265cec0` có 4 ca nút vượt đáy, 8 ca khuất câu trả lời và 4 ca viền chạm vùng trả lời. Giao diện trên hai mốc này giống nhau.
- Sau sửa, 16/16 ca đạt. Tại 568 × 320, đáy nút từ 342 xuống 308 px, sau Tab viền dừng ở 314 px. Tại 320 × 568, đáy câu trả lời từ 579,5 xuống 555,5 px. Với 390 × 844 và 1280 × 720, mở bảng và câu hỏi giữ trang ở đầu. Không có yêu cầu ghi dự án.
- Khi kiểm phím Enter trên “Sang Viết & sửa”, phát hiện bảng Đổi hoặc tạo dự án đang mở có thể chiếm 256/320 px. Chỉ khi nhảy đến kịch bản và thanh ghim không chừa đủ chỗ cho đích cùng lề 12 px mỗi bên, thu gọn bảng chọn như trong tour. Giữ nguyên phần đang viết, lựa chọn cảnh và dự án.
- Thêm 6 ca kích hoạt nút này. Ở `53e42fe`, thẻ cảnh bị khuất trên màn ngang trong cả hai ngôn ngữ, vượt đáy 65 px và 82 px. Bốn ca khác vừa chỗ ở 320 × 568 và 1280 × 720. Sau sửa, 22/22 ca và các kiểm tra Google giả lập hiện có đều đạt. Thẻ cảnh kết thúc ở 308 px trong tiếng Việt và 293 px trong tiếng Anh. Bảng chọn vẫn mở khi đủ chỗ.
- Kiểm bổ sung ở chế độ chuyển động mặc định với Tab, Shift+Tab, Enter, Space và Escape từ dấu hỏi tới các nút, hai câu hỏi, tour 1/7 và trở về. Kiểm cuộn tay, nhấn chuột, chạm, xoay và mở lại. Đạt 20/20 lượt trên Chrome, gồm 8 lượt bàn phím, 8 lượt chuột hoặc chạm và 4 lượt xoay bằng chuột hoặc chạm.
- Kiểm riêng bằng bàn phím với dự án mẫu không có ảnh, bảng chọn dự án mở sẵn, ở 320 × 260, 568 × 320, 320 × 568, 390 × 844 và 1280 × 720. Trước khi sửa đích của nút, 2 màn thấp bị cắt thẻ. Sau sửa đạt 5/5 khi đóng, mở lại Bot, sang Viết & sửa, đổi kích thước và nhấn Escape. Dự án giữ nguyên.
- Đo trên màu nền thực tế. Tương phản chữ của nút chính 9,84∶1, nút tour 8,48∶1, câu hỏi 9,68∶1, câu trả lời 15,08∶1, nút mở 14,52∶1. Viền tiêu điểm trong Bot 6,47∶1, ở nút mở 9,21∶1.

## Cách chạy

- Worktree riêng, `npm ci --offline --no-audit --no-fund` theo lockfile, Chrome 159, Playwright 1.65.1 trong thư mục tạm. `PYTHON_DOTENV_DISABLED=1`, không dùng tệp môi trường thật. Chỉ nối tới loopback, đặt `NODE_PATH` cho Playwright và `NEXT_PUBLIC_API_BASE_URL=http://127.0.0.1:8034`.
- Với từng cấu hình, build rồi khởi động Next trên cổng riêng. Đặt `AUTH_TEST_URL` hoặc `TOUR_TEST_URL` trỏ tới đúng máy chủ. `node tests/authentication.browser.cjs` dùng cấu hình Google, Firebase giả lập và cờ giao diện hai ngôn ngữ như bước cuối của `.github/workflows/checks.yml`.
- `pnpm typecheck && pnpm lint && pnpm test && pnpm build && git diff --check` đạt với 47 bộ frontend. Một lượt chạy lại trên máy tải cao hết 20 giây khi `checks-isolation.cjs` khởi động `pnpm`. Chạy lại nguyên chuỗi với cache Node tạm, giới hạn 2 luồng cho Go và Rayon, giữ nguyên thời gian chờ và kỳ vọng.
- `node tests/ui-language.browser.cjs` và `node tests/writing-language.browser.cjs` đạt khi bật bộ chọn, gồm 16 tổ hợp ngôn ngữ. `node tests/ui-language.browser.cjs --disabled` đạt khi tắt.
- `node tests/contextual-guide.browser.cjs` đạt 4/4. `node tests/onboarding-seven-steps.browser.cjs` đạt 67/67, kể cả các ca xoay sau khi mở lịch sử và Dàn cảnh của #632.
- `pnpm test:browser:screenplay-mobile` đạt 56/56 ở 320 và 390 px với `backend/tests/ui_workspace_fixture.py`, SQLite tạm đã xác minh và dịch vụ giả lập. Lượt đầu đạt 55/56. Ca `tien-do-tao-nhap` ở 390 px hết 10 giây khi chờ “Bản nháp Firstframe”, ảnh chụp sau đó đã hiện nội dung. Chạy lại toàn bộ với SQLite mới, cùng bản build và cùng giới hạn thời gian.
- `git diff --check origin/dev...HEAD` và `git diff --numstat origin/dev...HEAD` từ thư mục gốc. Tổng 7 tệp, +304/−17, 321 dòng.

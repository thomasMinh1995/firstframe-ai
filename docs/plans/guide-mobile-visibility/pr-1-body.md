## Hai lỗi trong Hướng dẫn sử dụng giai đoạn 1

Closes #644

Khi mở Trợ lý từ Dàn cảnh, hai nút thao tác và câu trả lời về PDF có thể bị cắt ở đáy màn hình. PR dùng lại cách căn vùng nhìn của Workspace, chừa chỗ cho viền tiêu điểm và giữ vị trí đọc sau khi người dùng tự cuộn. Khi bấm “Sang Viết & sửa”, chỉ thu gọn bảng chọn dự án nếu thanh ghim che thẻ cảnh hoặc ô đang viết. Giữ nguyên các bước tour, dữ liệu dự án và cơ chế đăng nhập.

| Thao tác | Trên dev | Sau khi sửa |
| --- | --- | --- |
| Mở Trợ lý ở 568 × 320 | Hai nút bị cắt 22 px | Đáy nút ở 308 px, viền sau Tab ở 314 px |
| Mở “Tải lại PDF ở đâu?” ở 320 × 568 | Câu trả lời xuống tới 579,5 px | Hiện trọn đến 555,5 px, tách khỏi viền câu hỏi |

## Kiểm chứng

- `node tests/authentication.browser.cjs` trên `0eb20d9` tái hiện cả hai lỗi trước khi sửa. Đối chiếu ở `53e42fe` có 12 ca bị khuất, 4 ca viền lấn vùng trả lời và 2 ca thẻ cảnh bị cắt sau khi bấm “Sang Viết & sửa” với bảng chọn dự án mở. Sau sửa, 22/22 ca và các kiểm tra Google giả lập hiện có đều đạt. Thẻ cảnh kết thúc ở 308 px trong tiếng Việt và 293 px trong tiếng Anh. Bảng chọn vẫn mở khi đủ chỗ. Hai mốc này và `a947279` có cùng mã frontend.
- Dùng Chrome 159, Playwright 1.65.1, tài khoản Google và API giả lập. Kiểm tiếng Việt và Anh ở 320 × 568, 568 × 320, 390 × 844, 1280 × 720. Đo trước thao tác có thể tự cuộn. Kiểm Tab, Shift+Tab, Enter, Space, Escape, con trỏ, chạm, xoay và cuộn tay. Không phát sinh ghi khi xem hướng dẫn.
- `pnpm typecheck && pnpm lint && pnpm test && pnpm build && git diff --check` đạt với 47 bộ frontend. Một lượt chạy lại trên máy tải cao hết 20 giây khi `checks-isolation.cjs` khởi động `pnpm`. Chạy lại nguyên chuỗi với cache Node tạm, giới hạn 2 luồng cho Go và Rayon, giữ nguyên thời gian chờ và kỳ vọng.
- `node tests/ui-language.browser.cjs` và `node tests/writing-language.browser.cjs` đạt khi bật bộ chọn, gồm 16 tổ hợp ngôn ngữ. `node tests/ui-language.browser.cjs --disabled` đạt khi tắt.
- `node tests/contextual-guide.browser.cjs` đạt 4/4. `node tests/onboarding-seven-steps.browser.cjs` đạt 67/67, kể cả các ca xoay sau khi mở lịch sử và Dàn cảnh của #632.
- `pnpm test:browser:screenplay-mobile` đạt 56/56 ở 320 và 390 px với `backend/tests/ui_workspace_fixture.py`, SQLite tạm đã xác minh và dịch vụ giả lập. Lượt đầu đạt 55/56. Ca `tien-do-tao-nhap` ở 390 px hết 10 giây khi chờ “Bản nháp Firstframe”, ảnh chụp sau đó đã hiện nội dung. Chạy lại toàn bộ với SQLite mới, cùng bản build và cùng giới hạn thời gian.
- `git diff --check origin/dev...HEAD` và `git diff --numstat origin/dev...HEAD` từ thư mục gốc. Tổng 7 tệp, +304/−17, 321 dòng.

[Kế hoạch và lệnh tái hiện](https://github.com/thomasMinh1995/firstframe-ai/blob/fix/guide-mobile-visibility/docs/plans/guide-mobile-visibility/plan.md) · Chưa kiểm trên staging hoặc điện thoại thật.

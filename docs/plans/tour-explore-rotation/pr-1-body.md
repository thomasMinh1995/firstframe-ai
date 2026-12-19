## Giữ vị trí khi xoay sau khi chọn Khám phá ở Lưu 7/7

Closes #631

1. Giữ mục lịch sử và tiêu đề khi đủ chỗ. Nếu lịch sử dài, ưu tiên mục đang chọn.
2. Giữ trọn nút thông tin dàn cảnh và viền khi phần giải thích đang mở.

Khi tour tạm dừng, đo lại vùng hiển thị sau khi thanh ghim hoặc khối công cụ đổi kích thước. Chỉ điều chỉnh khi đích còn tiêu điểm và người đọc chưa cuộn đi. Giữ nguyên bước, dự án và cách hiển thị lượt nháp.

## Kiểm chứng

- Trên dev `5c4ef7f`, mở Khám phá ở màn dọc rồi xoay khiến 14/14 ca lỗi. Với lịch sử VI ở 844 × 390, mục cần thấy nằm ở 746–763 px. Với dàn cảnh EN ở 667 × 375, nút ở 352–396 px, mất 21 px.
- Sau sửa, hai đích lần lượt ở 254–271 px và 194–238 px. Đạt 14/14 ca cũ và 32/32 ca khi mở rộng 4 kích thước × 2 ngôn ngữ × 2 đích × 2 chế độ Chrome. Đo trước khi tương tác để tránh trình duyệt tự cuộn.
- Thử bàn phím từ mở Bot đến thoát tour ở 320, 390 và 1280 px. Kiểm Tab, Enter, Shift+Tab, Escape, viền tiêu điểm, cuộn tay, chạm và giảm chuyển động. Tiếp tục đưa về tiêu đề Lưu 7/7, không ghi dữ liệu dự án.
- Chrome 159, Playwright 1.65.1, cài bằng lockfile trong worktree tách biệt. Tắt dotenv, chỉ dùng dự án mẫu, API local và dữ liệu thử. Lệnh tái hiện trong `docs/plans/tour-explore-rotation/plan.md`.

## Kiểm trước khi mở PR

- `pnpm typecheck && pnpm lint && pnpm test && pnpm build && git diff --check` đạt, gồm 46 bộ kiểm thử frontend.
- `node tests/onboarding-seven-steps.browser.cjs` đạt 67/67. `node tests/contextual-guide.browser.cjs` đạt 4/4, gồm chuyển dự án và điều kiện thực hành.
- `node tests/ui-language.browser.cjs` và `node tests/ui-language.browser.cjs --disabled` đạt trên hai bản build tương ứng.
- `pnpm test:browser:screenplay-mobile` đạt 56/56 ở 320 và 390 px với SQLite tạm riêng và dịch vụ giả lập của `backend/tests/ui_workspace_fixture.py`. Bản sao bộ kiểm thử dùng cổng loopback riêng. Lượt đầu 54/56 vì hết 10 giây khi đọc hoặc mở dự án ở 390 px trong `luu-thoi-luong-brief` và `cau-truc-gop-y`. Chạy lại toàn bộ với SQLite mới, giữ nguyên kỳ vọng và thời gian chờ.
- `node tests/authentication.browser.cjs` đạt với Firebase giả lập của CI. Kiểm lại các ca xoay sau đăng nhập Google mô phỏng đạt 14/14. Chưa kiểm trên staging hoặc điện thoại thật.
- `git diff --check origin/dev...HEAD` và `git diff --numstat origin/dev...HEAD` từ thư mục gốc. Tổng 6 tệp, +162/−14, 176 dòng.

# BK-07 frontend — Đích nhận xét và ngữ cảnh lân cận

Ngày 29/11/2026, nền dev `494b391` sau PR #127. Issue #128,
nhánh `codex/ff-sb-09-feedback-reading`, kế hoạch PR 9.

Panel trước đây hiển thị cùng note ở cả card chính/lân cận và giấu quote
trong nguồn đối chiếu. Người viết khó biết card nào đang được nhận xét.
Nay nhãn và quote đích hiện ngay cạnh nhận xét; mở card lân cận có chỉ báo
nó là ngữ cảnh. Dùng thứ tự targets backend đã lưu và `validatedTargets`,
không đoán nguồn từ text hoặc thêm field/API. Căn cứ gốc vẫn đọc được.
Suggestion là lựa chọn, uncertain vẫn trung tính; không thêm kết luận
nghệ thuật hoặc đồng nhất trích dẫn khớp với suy luận AI đúng.

## RED/GREEN và review

- `pnpm test` với `feedback-target-reading.cjs` trên nền thất bại ở
  assertion thiếu “Đoạn được nhận xét:”. Cùng test/assertions sau sửa xanh.
- Frontend typecheck, lint không warning, **29 suite**, production build
  và diff check đạt trong checkout sạch không env file. Không đổi dependency.
- Browser production với API giả: **1440/390/320 px** đều đạt. Hiện quote
  đích khi details còn đóng; đọc đúng lựa chọn đã lưu; card lân cận có
  vai trò rõ; đóng trả focus; buffer bẩn giữ nguyên, góp ý cũ không gắn lại
  vào bản mới; **0 request ghi/AI**, dữ liệu mock không đổi, không tràn ngang.
- Test browser mới vào CI cùng các suite hiện có, không sửa/nới assertion
  của browser legacy. Bộ `revision-targets.browser.cjs` cũ vẫn chưa đạt
  như [báo cáo backend](README.md); suite mới không đại diện mọi ca legacy.
- Đã đọc caller Workspace, metadata nguồn/đích và panel desktop/mobile;
  kiểm ảnh desktop/mobile, không phát hiện lỗi ở phần hiển thị mới.

Chỉ thay trình bày bằng metadata đã có, không autosave, gọi model, sửa
draft, tạo proposal hoặc nhận góp ý khi đọc. Backend không đổi trong PR 9;
CI vẫn chạy full backend. [Probe](README.md#probe-đối-chiếu-tối-thiểu-chưa-đạt)
chưa đạt và #96 còn mở; không nghiệm thu chất lượng nội dung. Pilot với
người viết thật bỏ qua theo yêu cầu, không ghi là đã hoàn tất.

Logs RED/GREEN/browser và screenshots lưu trong workspace
`artifacts/bk07-feedback-reading-20261129`. Tái lập browser bằng
`TOUR_TEST_URL=http://127.0.0.1:3034 NODE_PATH=/path/to/playwright/node_modules
node tests/feedback-target-reading.browser.cjs` sau production build/start.

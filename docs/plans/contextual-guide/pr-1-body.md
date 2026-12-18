Closes #511

## Trợ lý FirstFrame theo ngữ cảnh

- Mở dấu hỏi hoặc Bắt đầu hướng dẫn để xem bước tiếp theo ngay trong Không gian viết. Trợ lý trả lời câu hỏi nhanh, chỉ điểm cần thao tác, cho tiếp tục hoặc xem lại tour 7 bước.
- Quy tắc nhận trạng thái tối thiểu, trả nội dung và đích có kiểu. Lớp giao diện chỉ điều hướng, giữ quyền quyết định của tác giả. Xem [kế hoạch và hướng mở rộng cho Chatbot, Agent](https://github.com/thomasMinh1995/firstframe-ai/blob/feat/contextual-guide/docs/plans/contextual-guide/plan.md).
- Giai đoạn 1 chạy cục bộ, chưa thêm LLM, backend hay cơ chế tự thực hiện. Giữ #22 cho nghiệm thu với người dùng.

## Kiểm chứng

- RED trên dev `2137c01`. `node tests/contextual-guide.browser.cjs` thiếu vùng trợ lý khi mở từ Dàn cảnh. GREEN trên nhánh này, đổi dự án, quay lại bước 6 và không tự ghi hay gọi AI. Bổ sung suite này vào CI.
- `npm ci --offline --no-audit --no-fund` và `pnpm typecheck && pnpm lint && pnpm test && pnpm build && git diff --check` đạt 41 bộ frontend.
- Chrome 159 và Playwright 1.65.1, dự án giả lập, fixture SQLite tạm và provider giả. Bản sao test cục bộ dùng cổng 38680/38681. Tour 7 bước, thư viện, đọc góp ý và 52/52 ca kịch bản mobile đạt.
- Dùng Tab, Enter, Space, Escape trên 320, 390 và 1280 px để mở, chỉ nguồn và đóng. Không tràn ngang. Tương phản chữ từ 8,48:1 và focus từ 5,66:1 trên các cặp màu đã đo.
- Khi review, `node tests/resume-screenplay-scene.browser.cjs` báo sai tiêu điểm trên `d8c0223` khi chưa chọn cảnh. Đã sửa và chạy lại thành công trên 320, 390 và 1440 px với bản thử riêng ở cổng 38720/38721. Kiểm tra cả danh sách thu gọn và cảnh đang soạn.
- `git diff --check origin/dev...HEAD` và `git diff --numstat origin/dev...HEAD` · 473 dòng thêm, 20 dòng xóa, tổng 493/499.

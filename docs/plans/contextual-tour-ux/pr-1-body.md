Closes #518

## Hướng dẫn sử dụng giai đoạn 1

- Bước Chất liệu dùng đúng nhãn tiếng Việt hoặc tiếng Anh của thao tác khi ý tưởng mới, đã làm rõ, có câu hỏi hoặc còn lượt tạo nháp.
- Sau Thực hành, thông báo cạnh nút Tiếp tục hướng dẫn nêu việc cần làm, trạng thái xử lý hoặc tên bước sắp tới. Tải lại và thử lại sau lỗi đều giữ điều kiện chuyển bước.
- Bước Lưu thu gọn bộ chọn dự án để thẻ hướng dẫn không che “Đã lưu” và “Tùy chọn bản lưu”. Màn thấp có thể cuộn nội dung thẻ.
- Không thay đổi API, dữ liệu đã lưu hay quy tắc chuyển bước. Xem tour không tự chạy AI hoặc nhận đề xuất.

## Kiểm chứng

- Trên `dev` tại `46aa24f` (cùng frontend với `d48142e`), chạy `node tests/onboarding-seven-steps.browser.cjs` với bộ test mới. Có 16/20 ca trượt do sai nhãn, thiếu chỉ dẫn hoặc vùng lưu bị che. Bản sửa đạt 20/20 ca, tổng 21/21 kể cả nhóm cha.
- Sau khi tích hợp các thay đổi song ngữ đến `e3826e2`, kiểm lại lỗi tiếng Anh ở bước 2 trên dự án đã làm rõ. Bản sửa đạt 21/21 ca tour với mỗi cấu hình của `NEXT_PUBLIC_ENABLE_UI_LANGUAGE`. Đổi tiếng, tải lại và tiếp tục đúng bước, giữ nguyên tiếng sáng tác, không phát sinh lượt ghi. Đã kiểm thêm năm trạng thái lượt tạo nháp bằng cả hai tiếng.
- Sau lượt CI đầu, đã tái hiện lỗi 320 × 260 khi nhãn dài. Đo tiêu đề và nút đóng thay cho ngưỡng 128 px. Giữ nguyên ca gốc và thêm kiểm thử thanh lưu xuống dòng.
- Từ `frontend/` chạy `pnpm typecheck && pnpm lint && pnpm test && pnpm build && git diff --check` đạt, gồm 42 bộ test. `pnpm test:browser:screenplay-mobile` đạt 52/52 ca ở 320 và 390 px.
- Chạy `node tests/<tên>.browser.cjs` cho `contextual-guide`, `saved-library`, `feedback-target-reading`, `authentication` và `ui-language`. Dùng bản build production cục bộ trong worktree sạch, tắt dotenv, SQLite tạm, AI và đăng nhập Google giả lập.
- Chrome trên 390 × 844, 320 × 640, 320 × 260, 1470 × 780 và 1470 × 960. Tab, Shift+Tab, Space, Enter đi hết tour, tiêu điểm rõ và quay về trạng thái lưu. Bước 7 không che hai điều khiển, không tràn ngang. Tương phản thông báo 5,95∶1, nút chính 9,84∶1 và viền tiêu điểm từ 5,66∶1.
- Đối chiếu `git diff --check origin/dev...HEAD` và `git diff --numstat origin/dev...HEAD`. Thêm 363, xóa 34, tổng 397 dòng trên 10 tệp, gồm tài liệu và test.

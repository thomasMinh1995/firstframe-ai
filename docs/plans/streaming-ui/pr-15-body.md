# PR 15 · Gom cập nhật React và bảo vệ vị trí đọc
P0 · `feat/stream-preview-renderer` → `dev` · Sau #756 · [Kế hoạch và lệnh kiểm](https://github.com/thomasMinh1995/firstframe-ai/blob/feat/stream-preview-renderer/docs/plans/streaming-ui/pr-15-plan.md)

Vùng đọc dùng lại kiểu chữ kịch bản, nhận các khối đã kiểm từ một lượt và giữ phần tạm bên ngoài dự án. Chỉ thành phần đọc đăng ký nhận cập nhật. PR 16 nối dữ liệu của Trợ lý vào thành phần này.

- [x] Đưa 200 khối trước một khung hình. React Profiler ghi một lần cập nhật vùng đọc, đủ khối và đúng thứ tự. Thành phần cha không render lại.
- [x] Khi có kết quả trước khung hình, không vẽ lại phần tạm. Đã thử thu hồi, tab ẩn, đổi lượt, tháo vùng đọc, thu gọn và mở lại đúng lượt.
- [x] Giữ vị trí khi cuộn lên, chuyển ngôn ngữ và nhận thêm thoại. Theo dõi tiếp bằng bàn phím. Chỉ trả tiêu điểm về trạng thái khi người đọc còn ở trong vùng vừa gỡ.

## Bằng chứng
Trên `15ba4c2221`, `stream-renderer.cjs` chỉ thấy tiến độ, thiếu câu thoại của MẸ trong *Vải đầu mùa*. Khi thử bộ gom với thành phần nền, Chrome hiển thị 0/200 khối. Sau sửa, đạt 200/200. Đã bắt và sửa một lần cập nhật thừa khi tự cuộn, lỗi kéo xuống cuối trước khi nhận sự kiện cuộn và mất tiêu điểm khi kết thúc.

Đạt ở 320, 390 và 1280 px với Tab, Shift+Tab, Home, Enter và chế độ giảm chuyển động. Tương phản chữ 15,08:1, viền 4,27:1, tiêu điểm 6,47:1. Đã chạy `pnpm typecheck && pnpm lint && pnpm test && pnpm build && git diff --check` trên Node 24 với 51 bộ frontend, build 11/11. `pnpm test:browser:screenplay-mobile` đạt 56/56. `node tests/assistant-stop.browser.cjs --keyboard` đạt 14/14, gồm Escape, dừng, mất phản hồi và kết quả về cùng lúc.

`node tests/ui-language.browser.cjs` với bộ chọn bật và `--disabled` khi tắt, `node tests/writing-language.browser.cjs` cùng `node tests/streaming-acceptance.browser.cjs` đều đạt. Kiểm đủ 16 ca SI với fixture `streaming_acceptance_fixture.py`, không lọc. Dùng Chrome, provider giả và SQLite tạm, tắt dotenv. Bản QA phụ đổi cổng sang 3184/8184 do cổng mặc định bận. Đã thêm lại dữ liệu mẫu còn thiếu vào bản sao kiểm thử và bỏ dòng đếm trùng trước lượt xác nhận cuối.

Khi tự review, đã tái hiện lỗi mở lại Trợ lý đưa vị trí đọc từ 83 px về 0. Chỉ khôi phục sau khi hộp thoại có kích thước. Kiểm hồi quy giữ đúng 127 px và kiểm với ReviewPanel giữ 83 px sau Escape, nhận thêm khối rồi mở lại bằng Enter ở cả ba kích thước.

Đối chiếu `git diff --check origin/dev...HEAD` và `git diff --numstat origin/dev...HEAD` tại gốc.

Quay lui bằng cách bỏ nguồn xem tạm. Giữ tiến độ và phương án đã lưu. Tổng 488 dòng thêm và xóa tính cả tài liệu.

Closes #761

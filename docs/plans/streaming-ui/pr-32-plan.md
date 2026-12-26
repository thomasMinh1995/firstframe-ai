# Streaming UI 32 · Giữ vị trí thẻ và tiêu điểm khi lưu Story plan

Refs #824

Nhánh `fix/stream-plan-scroll-anchor` vào `dev`, SHA nền `4c80f544375dacdf55d58c2cf63cf02f578ff954`. Sau #832, độc lập với PR 33. Dự toán 200 dòng, tối đa 499 dòng. [Kết quả trước sửa](https://github.com/thomasMinh1995/firstframe-ai/issues/824#issuecomment-8096888163).

## Mục tiêu và kiểm chứng

- Dùng Vải đầu mùa theo README, fixture SI-03 với hai cảnh. Khi tạm dừng trước khi có dòng cảnh, giữ thẻ đang đọc qua chuyển bước Story plan sang Đối chiếu Story plan. Nếu bàn phím đang ở ô theo dõi, Page Up không được đẩy ô ra khỏi màn hình. Space phải trở lại bước hiện hành. Giữ nguyên cách đọc, cuộn tự do và chuyển cảnh đang có.
- Đỏ trên nền với `node tests/draft-live.browser.cjs` khi thẻ lệch quá 3 px hoặc mất tiêu điểm. Xanh ở 320 × 720, 390 × 900 và 1280 × 900 khi thẻ lệch ≤ 3 px, focus hiển thị đúng, không tràn ngang, giữ nguồn và chỉ tạo một lần. Dùng Tab, Space, Page Up, Enter, giảm chuyển động và cả cuộn bánh xe. Không thay cờ hoặc cách gọi provider.

## Phạm vi nghiệm thu

- Checkout cách ly, tắt dotenv, SQLite mới và provider giả. Kiểm hồi quy xác định trên cùng nền, 0 lần gửi Vertex, 0 token thật, không phí mới. Không sửa staging hay production.
- Từ frontend chạy `pnpm typecheck && pnpm lint && pnpm test && pnpm build && git diff --check`, mobile 320/390 và các suite liên quan. Kiểm diff, issue, tự review và theo dõi CI. Giữ #824 mở chờ kiểm trên staging khi có quyền merge và ngân sách riêng.

## Kết quả trên fixture

- Trên nền `4c80f544`, thêm cổng `planning` và chạy `node tests/draft-live.browser.cjs` với hai cờ sự kiện nháp bật. Ca mới báo `paused plan card drift 74.234375` ở 320 px.
- Khi tạm dừng theo dõi, đo thẻ đầu tiên nhìn thấy trước khi React cập nhật. Bù phần dịch chuyển do lưu kế hoạch. Page Up đầu tiên từ ô đang theo dõi giới hạn cuộn tới đầu kế hoạch, các phím sau vẫn cuộn tự do. Giữ luồng sự kiện.
- Chrome 159, Next production, SI-03 localhost 3055/8055, giảm chuyển động. 8/8 đạt. Thẻ lệch 0,234375 / 0 / 0 px ở 320 / 390 / 1280. Khi chuyển cảnh, độ lệch tuyệt đối tối đa 0,40625 px. Tab tới ô theo dõi, Page Up giữ focus trong màn hình, Space theo lại đúng bước. Không tràn ngang, một POST, một kết nối trong ca theo dõi, nguồn nguyên vẹn.
- Kiểm bổ sung ngoài suite bằng bản sao ca kế hoạch, chuyển động mặc định, tăng 80 px phía trên khi chuyển bước và thêm 290 px ở 320. Đạt cả ba kích thước, độ lệch tối đa 0,234375 px. Đây là mô phỏng biến thiên chiều cao.
- Chuỗi frontend ở trên đạt 53 suite và build. `pnpm test:browser:screenplay-mobile` đạt 62/62 trên 320 và 390 px. Tự review và CI theo dõi trên PR. Cần xác minh lại trên staging sau khi được phép.

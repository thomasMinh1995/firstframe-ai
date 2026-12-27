# Streaming UI 34 · Giữ thẻ và tiêu điểm khi Story plan chờ tác giả duyệt

Refs #824

Nhánh `fix/stream-pending-turn-anchor` vào `dev` từ `6b27c35021d42605dfe4fb358b53a668ffe63534`. Sau #836, độc lập với PR 35. Dự toán 170 dòng, tối đa 499. [Đối chứng staging](https://github.com/thomasMinh1995/firstframe-ai/issues/824#issuecomment-8109729316).

## Mục tiêu và nghiệm thu

- Khi người đọc tạm dừng bằng Page Up trong Story plan, giữ thẻ qua cả cập nhật muộn khi lượt chuyển sang chờ tác giả duyệt phần thân. Trả tiêu điểm về điều khiển hoặc trạng thái còn hiển thị nếu ô theo dõi vừa bị gỡ. Không lấy tiêu điểm khi người đọc đã chuyển đi. Không thay đổi điều kiện duyệt hoặc tiếp tục nháp.
- Đỏ nếu thẻ lệch quá 3 px sau khi bố cục ổn định hoặc tiêu điểm rơi về body. Xanh khi giữ thẻ, tiêu điểm và nguồn, không tạo lại, không gọi Writer. Giữ ca tiếp tục bằng Space và chuyển cảnh bình thường.

## Cách kiểm

- Dùng Vải đầu mùa từ README và dữ liệu QA #824. Kiểm bằng Chrome ở 320 × 720, 390 × 900 và 1280 × 900. Dùng bàn phím, kiểm viền focus, không tràn ngang và chế độ giảm chuyển động.
- Chạy `node tests/draft-live.browser.cjs` với fixture SI-03, hai cờ sự kiện nháp bật trên localhost 3055/8055. Cách ly SQLite, tắt dotenv, provider giả, không dùng Vertex.
- Từ frontend chạy `pnpm typecheck && pnpm lint && pnpm test && pnpm build && git diff --check`, `pnpm test:browser:screenplay-mobile` trên fixture Workspace và các suite liên quan. Tự review và kiểm tra CI trên head cuối. Mở PR nháp, giữ #824 chờ kiểm thực tế sau merge.

## Kết quả cục bộ

- Trước sửa, thẻ ở 320 px lệch 125,30 px khi chuyển sang `partial/pending_turn`. Bản sửa đầu vẫn trượt khi cảnh báo đổi chiều cao muộn. Đã bổ sung ca tăng chiều cao thêm 64 px và theo dõi thay đổi bố cục đến khi người đọc tự cuộn hoặc rời thẻ.
- Chrome với SI-03 đạt 13/13. Khi tạm dừng, độ lệch tuyệt đối ở 320, 390 và 1280 px lần lượt là 0,297, 0,063 và 0,141 px. Khi đã chuyển tiêu điểm đi, điều khiển đang đọc giữ tiêu điểm. Khi còn theo dõi ở 320 px, trình duyệt cuộn 384,30 px để hiện nút nhận tiêu điểm. Ngưỡng 3 px áp dụng khi tạm dừng.
- Tab, Page Up, Enter, Space và kiểm tra tràn ngang đạt. Ca chờ duyệt chỉ tạo một lượt, giữ nguồn, không gọi Writer. Kiểm tra hồi quy luồng sự kiện và dự phòng đạt.
- Typecheck, lint, 53 bộ kiểm thử frontend, build, kiểm tra diff và 62/62 ca mobile đạt. Backend đạt 109 ca qua `python -m pytest -q tests/test_family_story_turns.py tests/test_story_turn_guidance.py tests/test_draft_runs.py`.
- Chưa nghiệm thu lại trên staging. Không phát sinh lượt Vertex.

## Streaming UI 44 · Giữ vị trí thẻ khi dàn cảnh bị từ chối

Refs #824

Nhánh `fix/stream-rejected-anchor` vào dev `59ae2054b1f5e2dcdf8a40b81726d6f45d464f95`. Độc lập, dự toán 125 dòng, tối đa 499 kể cả tài liệu. [Biên bản trước](https://github.com/thomasMinh1995/firstframe-ai/issues/824#issuecomment-8136932829). Mở nháp, không merge, deploy, dùng Vertex hoặc đổi quota.

### Nghiệm thu

Đợi Dàn cảnh, Page Up và đo đỉnh thẻ đầu nhìn thấy trước và sau từ chối ở 320 × 720, 390 × 900, 1280 × 900. Ngưỡng 3 px. Focus trong khung, giữ Tab/Space/Enter, không kéo lại khi chủ động cuộn, không tràn hay khởi tạo trùng. Kiểm khi cảnh báo về muộn, đang đọc và đang theo. Giữ kiểu thẻ và màu theo DESIGN.md. RED dự kiến 166,70 / 141,06 / 65,14 px vượt ngưỡng. GREEN trên cùng fixture draft-live.

- Vải đầu mùa, 120 giây, hai cảnh. Bộ phát triển xác định, một lần mỗi ca trên mỗi bản đối chứng. Ngưỡng tất cả đạt. Tách kiểm thử giả lập khỏi chất lượng model. Không đổi prompt hay dịch vụ. Giữ issue mở chờ kiểm chứng Writer thật.
- Worktree riêng, tắt dotenv, SQLite tạm, provider giả. Cài npm ci theo lockfile. Chạy `cd frontend && pnpm typecheck && pnpm lint && pnpm test && pnpm build && git diff --check`, `pnpm test:browser:screenplay-mobile`, Chrome giảm chuyển động với `node tests/draft-live.browser.cjs` và `node tests/draft-tab-sync.browser.cjs`. Kiểm diff, check_pr, tự review và theo dõi CI trên từng head.

### Cách sửa và đối chứng

- Giữ thẻ đang xem ở bước Dàn cảnh qua lúc từ chối, bù thay đổi chiều cao cảnh báo bằng ResizeObserver. Ưu tiên giữ nút đọc hoặc ô bật thẻ có tiêu điểm trong khung. Ngừng bù khi người đọc cuộn hoặc chuyển focus. Không thay đổi CSS hay nội dung. Lần Page Up đầu khi đang theo dõi ở Dàn cảnh chừa chỗ cho điều khiển phía trên thẻ đầu. Các lần sau cuộn tự do.
- Đối chứng cục bộ từ nhóm paused của draft-live. Đợi cuộn ổn định rồi so cùng thẻ trước và sau cảnh báo. Ở 320 px, trước sửa thẻ đầu nhìn thấy là Ý đồ, sau sửa là Đọc ý tưởng. Từng phép đo đối chiếu cùng một thẻ trong một lần chạy.

| Khung | RED trên 59ae205 | GREEN, lệch có dấu |
|---|---:|---:|
| 320 × 720 | +166,703125 px | −0,296875 px |
| 390 × 900 | +141,0625 px | +0,0625 px |
| 1280 × 900 | +65,140625 px | +0,140625 px |

- Trong lúc sửa, ở 320 px có lần giữ được thẻ nhưng ô bật thẻ ra ngoài vùng nhìn. Đã sửa và kiểm cả focus ngay khi từ chối và khi cảnh báo cao thêm 150 px, kể cả sau cuộn chủ động. Kiểm quay lại đúng nút đọc bằng Tab và Enter, nguồn, một POST và không gửi Writer sau từ chối.
- GREEN với 28/28 ca Chrome đồng bộ và nháp, 62/62 mobile, typecheck, lint, 53 bộ frontend và build. Không dùng Vertex. Cần xác minh lại trên staging.

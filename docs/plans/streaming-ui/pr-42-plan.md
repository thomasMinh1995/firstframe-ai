## Streaming UI 42 · Giữ tiêu điểm khi tạm dừng sớm ở bước Đọc ý tưởng

Refs #824

Nhánh `fix/stream-early-pause` vào dev `08497635ec73052d942c9a3ace92e3481d769089`. Dựa trên [nghiệm thu sau #853](https://github.com/thomasMinh1995/firstframe-ai/issues/824#issuecomment-8125070382). PR 42 và 43 độc lập, dự kiến 145 dòng cho PR này, tối đa 499. Giữ nháp, chưa merge, không deploy, không gọi Vertex.

### Nghiệm thu và cách kiểm

- Vải đầu mùa 120 giây, hai cảnh. Cố định bước Đọc ý tưởng bằng fixture để Page Up trước Story plan. Tạm dừng theo dõi bằng bàn phím, giữ ô điều khiển và thẻ đầu trong vùng nhìn. Dịch chuyển thẻ còn thấy tối đa 3 px, kể cả lúc hiện cảnh báo. Lần cuộn tiếp theo phải tự do. Khi không có thẻ nhìn thấy, kiểm ô bật thẻ có focus vẫn trong khung sau khi cảnh báo đến muộn. Không kéo lại sau khi người đọc chủ động cuộn. Giữ nguyên thẻ, CSS và chữ hiện có theo DESIGN.md.
- RED trên nền bằng `node tests/draft-live.browser.cjs` ở 320 × 720, dự kiến không thấy thẻ hoặc focus ra ngoài khung. Sau sửa chạy lại cùng kỳ vọng, thêm 390 × 900 và 1280 × 900. Kiểm Tab, Space, Page Up, viền focus, không tràn ngang, nguồn nguyên vẹn, một POST, điều khiển theo dõi cảnh 2 và quay về đúng nút đọc.
- Cách ly SQLite tạm, dotenv tắt, provider giả, không có cuộc gọi AI thật. Cài npm ci theo lockfile rồi `cd frontend && pnpm typecheck && pnpm lint && pnpm test && pnpm build && git diff --check`. Chrome giảm chuyển động với draft-tab-sync và draft-live, kiểm mobile 320 và 390 px, diff, check_pr, tự review và CI. Cần nghiệm thu chuyển cảnh thật riêng để đóng #824.

### Cách sửa

- Giới hạn lần Page Up đầu ở Đọc ý tưởng, Ý đồ và Story plan để vẫn thấy thẻ đầu. Khi đã tạm dừng, các lần cuộn sau theo ý người đọc.
- Dùng thẻ đang xem làm mốc cả lúc chuyển bước khi chưa có thẻ nào mang `aria-current` nhưng ô theo dõi vẫn có focus. Nếu không còn thẻ nhìn thấy, giữ ô bật thẻ trong khung khi cảnh báo về muộn. Ngừng bù vị trí khi người đọc cuộn hoặc chuyển tiêu điểm khỏi ô đó.
- Fixture SI-03 chỉ giữ lần phân tích đầu ở các ca mới. Không thay API, cờ môi trường hay hành vi gọi AI của sản phẩm.

### Kiểm chứng

- RED ở 320 px trên 0849763. `early` không tìm thấy thẻ Đọc ý tưởng trong vùng nhìn sau Page Up. Sau khi sửa phép đo cho tình huống không còn thẻ, chạy riêng `past-cards` trên nền cũng thấy ô bật thẻ có focus ngoài khung.
- Bản trung gian đã có lần đạt nhưng khi kiểm lặp phát hiện thẻ lệch 230,296875 px lúc chờ duyệt. Ghi nhận có khoảng giữa các bước khi ô theo dõi còn focus mà không có thẻ hiện hành. Thêm xử lý khoảng này rồi chạy lại 6 lần ở 320 px, cả 6 đạt. Đã sửa cảnh báo phụ thuộc React Hook và chạy lại chuỗi kiểm.
- Trên bản ghép tạm với PR 43, ở 390 px khi trang đang ở đầu, nút điều hướng biến mất giữa hai bước làm hàng nút co 56 px. Trình duyệt không thể cuộn lên thêm để bù. Giữ chỗ của nút trong khi lượt nháp đang chạy, ẩn và vô hiệu hóa khi chưa có đích. Kiểm lặp 10/10 lần đạt, trong đó 7 lần ghi nhận khoảng trống giữa hai bước. Tọa độ thẻ giữ ở 713,921875 px từ Đọc ý tưởng đến Story plan.
- Với PR 43 ở `b2eb0da`, 364/364 ca backend tập trung và 26/26 ca Chrome đạt. Khi tạm dừng sớm, độ lệch tuyệt đối lúc chờ duyệt lần lượt là 0,296875 px (320), 0,0625 px (390) và 0,140625 px (1280). Khi cuộn qua hết thẻ ở 320, ô thay thế có tiêu điểm vẫn trong khung sau khi thêm khoảng cảnh báo. Sau lần Page Up tiếp theo, chiều cao thay đổi không kéo người đọc trở lại.
- Nhánh riêng đạt typecheck, lint, 53 bộ frontend, build, 62/62 ca mobile và 26/26 ca Chrome cho đồng bộ và luồng nháp. Các độ lệch khi tạm dừng sớm khớp bản ghép. Với hai cảnh giả lập và theo dõi lại cảnh 2, lệch tuyệt đối tối đa 0,40625 px. Đã loại hai tệp Next tự sinh. Giữ #824 mở đến khi nghiệm thu thật.

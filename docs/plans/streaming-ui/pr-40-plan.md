## Streaming UI 40 · Giữ tiêu điểm bàn phím khi dàn cảnh bị từ chối

Refs #824

Nhánh `fix/stream-outline-focus` → dev `56ea79928edb503fd8f02701725c88719b6ac27f`. PR 39 trước, PR 40 độc lập. Mỗi PR dưới 500 dòng, dự kiến 135. Dựa trên [nghiệm thu sau #848](https://github.com/thomasMinh1995/firstframe-ai/issues/824#issuecomment-8115349545). Mở nháp. Không merge. Không gọi Vertex hoặc đổi giới hạn, prompt hay production.

- Dùng giao diện và CSS sẵn có, luồng Vải đầu mùa từ fixture streaming, cùng trạng thái dàn cảnh bị từ chối như staging. Trước khi chạy giữ nút tạo. Đang chạy cho phép bật, tạm dừng theo dõi. Nếu ô theo dõi có focus bị gỡ, trả focus về điều khiển card còn hiện, không giành focus khác. Giữ khả năng đọc, quay lại và không gửi thêm. Không thay luồng thành công hay pending_turn.
- RED rồi GREEN với `node tests/draft-live.browser.cjs` và ca kiểm từ chối dàn cảnh. Dự kiến focus rơi về body trên nền. Sau sửa phải nhìn thấy focus qua bàn phím, không tràn ngang, giữ nguồn, kiểm khi đã tạm dừng và khi focus ở nơi khác. Dùng Chrome local, giảm chuyển động ở 320, 390 và 1280 px.

Cách ly SQLite tạm, dotenv tắt, không gọi mạng AI. Kỳ vọng toàn bộ ca hồi quy đạt. Cài npm ci theo lockfile, `cd frontend && pnpm typecheck && pnpm lint && pnpm test && pnpm build && git diff --check`, mobile 320/390, draft-tab-sync và draft-live. Tự review diff, check_pr và đợi CI. Giữ issue mở đến khi xác minh chuyển cảnh thật.

### Kết quả

- Với fixture Vải đầu mùa, provider giả trả một cảnh cuối thiếu tên người nói trong danh sách. Bộ kiểm dàn cảnh thật từ chối sau hai phản hồi giả giống nhau, trả speaker_cast. Chỉ có một POST tạo nháp, không gọi Writer. Cả ý tưởng và bản đang viết được giữ nguyên.
- RED trên 56ea799 ở 320 px với draft-live. Sau khi bỏ ô theo dõi, activeElement là body. GREEN sau sửa ở 320 × 720, 390 × 900 và 1280 × 900. Tab và Space để theo dõi, Page Up tạm dừng, Space tiếp tục. Khi ô biến mất trong lúc có focus, trả về nút bật card và hiện viền focus. Khi đã dùng Tab tới nút đọc thì giữ ở đó, đưa nút vào khung nhìn nếu cảnh báo mới đẩy nó xuống. Tab và Enter mở Story plan rồi quay về đúng nút đọc. Kiểm giảm chuyển động, không tràn ngang và cả khi đã tạm dừng. Không đổi CSS, nội dung tác giả hoặc thao tác xác nhận.
- 22/22 ca draft-live và draft-tab-sync đạt. Trong một lần chạy song song, ca cũ pending_turn ở desktop sau khi Tab lệch 65,14 px. Khi kiểm lại không đổi mã hoặc ngưỡng 3 px, độ lệch là 0,14 px. Các ca mới đều đạt trên lượt đầy đủ. Chưa kiểm lại trên staging.
- Typecheck, lint, 53 bộ frontend, build và diff đạt. 62/62 ca mobile đạt trên fixture cách ly. Cặp cổng mặc định đang bận nên dùng bản sao suite và fixture chỉ đổi cổng sang 3040/8040 ngoài diff. Ca pending_turn sau Tab trên frontend nền cũng đạt 0,14 px. Không đổi ngưỡng. Nếu cần hoàn tác, revert PR này, không đổi dữ liệu.

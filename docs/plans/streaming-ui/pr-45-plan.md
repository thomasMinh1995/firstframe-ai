## Streaming UI 45 · Tách hành động vào cảnh cuối và giữ một lần kéo ghế

Refs #824

Nhánh `fix/stream-story-entry-boundary` vào dev `59ae2054b1f5e2dcdf8a40b81726d6f45d464f95`. Độc lập, dự toán 330 dòng, tối đa 499 kể cả tài liệu. [Biên bản trước](https://github.com/thomasMinh1995/firstframe-ai/issues/824#issuecomment-8136932829). Mở nháp, không merge, deploy, dùng Vertex hoặc đổi quota.

### Nghiệm thu

Dựng lại phần thân gộp việc dắt xe với vào bếp và hai trường kết lặp thao tác từ biên bản. Trên nền dự kiến còn sai ranh giới và lặp kéo ghế. Sau sửa phải giữ chuyển biến, đưa thao tác đặt túi và xoa tay về cảnh trong bếp, hành động mẹ và câu thoại đúng một lần, đúng điểm cắt. Không tự thay nguồn, không ghi đè phần khóa, không suy diễn khi không đủ căn cứ. Kiểm phiên bản nháp cũ và các ca mâu thuẫn. Chạy python -m pytest -q tests/test_stream_story_transition.py tests/test_author_action_sequence.py và hồi quy liên quan.

- Vải đầu mùa, 120 giây, hai cảnh. Bộ phát triển xác định, một lần mỗi ca trên mỗi bản đối chứng. Ngưỡng tất cả đạt. Tách kiểm thử giả lập khỏi chất lượng model. Không đổi prompt hay dịch vụ. Giữ issue mở chờ kiểm chứng Writer thật.
- Worktree riêng, tắt dotenv, SQLite tạm, provider giả. Cài npm ci theo lockfile. Chạy `cd frontend && pnpm typecheck && pnpm lint && pnpm test && pnpm build && git diff --check`, `pnpm test:browser:screenplay-mobile`, Chrome giảm chuyển động với `node tests/draft-live.browser.cjs` và `node tests/draft-tab-sync.browser.cjs`. Kiểm diff, check_pr, tự review và theo dõi CI trên từng head.

### Cách xử lý

- Khi có yêu cầu chuyển biến và thứ tự đặt đồ rõ ràng, nhận diện phần chuyển biến nối sang địa điểm thứ hai bằng cụm “cho đến khi vào… đặt…”. Kiểm cả trường hợp chuyển biến nằm cuối phần lựa chọn. Xác minh chuyến đi, sự cố, quyết định, chuyển động, vật, địa điểm và kết quả với nguồn. Chỉ tách khi đối chiếu được trọn vẹn và đúng người. Giữ lời mở cùng lựa chọn, lấy chuyển biến, thao tác vào bếp và lời kết từ nguồn. Các cách diễn đạt ngoài tập đã kiểm không được tự suy diễn.
- So phần nhắc lại lời dẫn với lời dẫn tác giả đã xác nhận. Chỉ cắt phần trùng, bảo toàn trạng thái trước đó và câu thoại. Từ chối ghép khi sai người, vật, mục đích, kết quả hoặc có thêm hành động. Chuẩn hóa ký tự tổ hợp trong chỉ dẫn cắt, giữ nguyên câu trích. Chính sách `author_scene_policy` 22 → 23. Nháp cũ đọc được, tiếp tục khác cấu hình bị chặn trước khi gọi provider.

### Đối chứng

| Phiên bản | Đạt | Trượt | Chặn / chưa chạy |
|---|---:|---:|---:|
| Nền 59ae205, bộ mở rộng | 366 | 32 | 0 / 0 |
| Bản sửa | 398 | 0 | 0 / 0 |

- RED đầu tiên trượt 28/394. Kiểm riêng ký tự tổ hợp, trường gộp và thao tác lặp ngoài ca chuyển cảnh phát hiện thêm trường hợp cần xử lý. Đã chạy lại cả hai bản với 398 ca. Kiểm tích hợp qua đánh giá đến đúng một yêu cầu dàn cảnh giả sử dụng bản lưu, không gửi Writer. Khi thiếu chuyển biến, dừng trước đánh giá và dàn cảnh, nguồn giữ nguyên.
- Hồi quy `python -m pytest -q tests/test_author*.py tests/test_draft*.py tests/test_*story*.py tests/test_*cut*.py tests/test_*plan*.py tests/test_performed_action_order.py tests/test_work_prerequisites.py tests/test_stream_closing*.py tests/test_staging_scene_evidence.py tests/test_*outline*.py tests/test_linked_motion.py tests/test_short_film*.py tests/test_scene*.py` đạt 3.255/3.255, có 7 cảnh báo Pydantic về dữ liệu thoại giả trong test_short_film_ending. Đạt typecheck, lint, 53 bộ frontend, build, 62/62 ca mobile và 26/26 ca trình duyệt đồng bộ và nháp. Kiểm ghép cục bộ ba nhánh đạt 553/553 ca backend tập trung.
- Đối chứng dùng nội dung QA hiển thị và các giả thuyết phân trường, chưa biết cấu trúc thực của lượt Vertex. Chưa nghiệm thu lại trên staging.

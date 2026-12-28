## Streaming UI 46 · Đối chiếu người nói với nhân vật cảnh cuối và phân loại lỗi

Refs #824

Nhánh `fix/stream-closing-speaker-evidence` vào dev `59ae2054b1f5e2dcdf8a40b81726d6f45d464f95`. Độc lập, dự toán 300 dòng, tối đa 499 kể cả tài liệu. [Biên bản trước](https://github.com/thomasMinh1995/firstframe-ai/issues/824#issuecomment-8136932829). Mở nháp, không merge, deploy, dùng Vertex hoặc đổi quota.

### Nghiệm thu

Đối chiếu người nói và danh sách nhân vật, chuẩn hóa cách ghi có bằng chứng. Phân loại riêng dữ liệu thiếu hoặc mơ hồ và sai tên bằng mã đã lọc. Không suy ra danh tính, tự thêm người, đổi câu thoại, bỏ qua kiểm chứng, gửi lại yêu cầu hay để lộ dữ liệu model. Kiểm phản hồi cũ, tiếng Việt, tiếng Anh và lỗi sau sửa. RED dự kiến cách ghi hợp lệ bị chặn hoặc chẩn đoán chung. GREEN với python -m pytest -q tests/test_stream_closing_cast.py tests/test_outline_speaker_diagnostics.py và bộ liên quan.

- Vải đầu mùa, 120 giây, hai cảnh. Bộ phát triển xác định, một lần mỗi ca trên mỗi bản đối chứng. Ngưỡng tất cả đạt. Tách kiểm thử giả lập khỏi chất lượng model. Không đổi prompt hay dịch vụ. Giữ issue mở chờ kiểm chứng Writer thật.
- Worktree riêng, tắt dotenv, SQLite tạm, provider giả. Cài npm ci theo lockfile. Chạy `cd frontend && pnpm typecheck && pnpm lint && pnpm test && pnpm build && git diff --check`, `pnpm test:browser:screenplay-mobile`, Chrome giảm chuyển động với `node tests/draft-live.browser.cjs` và `node tests/draft-tab-sync.browser.cjs`. Kiểm diff, check_pr, tự review và theo dõi CI trên từng head.

### Cách sửa

- Với lượt nháp dạng danh sách có câu cuối được giữ riêng, chỉ tách cặp tên khi có đúng một chỉ dẫn giới hạn nhân vật khớp trọn hai tên. Bổ sung cách viết liền dấu &, dấu phẩy Unicode và dấu liệt kê. Nhận nhãn có đúng một dấu hai chấm cuối khi cặp đã được xác nhận và chưa có câu thoại trong hành động. Giữ kiểm tra người nói, lời dẫn và nhân vật sau chuẩn hóa. Không thay thế bí danh, ghép tên gần giống hoặc bổ sung người.
- Giữ mã `speaker_cast` và hợp đồng sửa dàn cảnh. Ở lần từ chối cuối, trả thêm `reason` tùy chọn thuộc danh sách đóng. Phân biệt danh sách trống, tên người nói để trống, cách ghi khó tách và tên không có trong danh sách. Thông báo Việt và Anh chỉ dùng mẫu cố định. Gặp dữ liệu cũ, lạ hoặc mâu thuẫn thì dùng thông báo chung. Không trả tên, lời thoại, prompt hay dữ liệu thô.
- Thêm `outline_cast_policy` 1 để phân biệt thay đổi cách đối chiếu tên với chính sách ghép hành động. Nháp thiếu phiên bản vẫn đọc được, tiếp tục bị chặn khi cấu hình khác. Không thêm lượt sửa, không đổi giới hạn hay prompt.

### Đối chứng và giới hạn

- RED trên 59ae205 với `python -m pytest -q tests/test_stream_closing_cast.py tests/test_outline_speaker_diagnostics.py --tb=short` trượt 12/45 ca. Kiểm frontend `pnpm test` trượt ở draft-workflow.cjs vì chỉ có thông báo chung. GREEN 45/45, kiểm cả lời dẫn xung đột, người vắng mặt, tên lặp, Unicode, dữ liệu cũ, lý do lạ và hợp đồng sửa.
- Hồi quy `python -m pytest -q tests/test_author*.py tests/test_draft*.py tests/test_*story*.py tests/test_*cut*.py tests/test_*plan*.py tests/test_performed_action_order.py tests/test_work_prerequisites.py tests/test_stream_closing*.py tests/test_staging_scene_evidence.py tests/test_*outline*.py tests/test_linked_motion.py tests/test_short_film*.py tests/test_scene*.py` đạt 3.244/3.244, 7 cảnh báo Pydantic ở test_short_film_ending về thoại giả. Typecheck, lint, 53 bộ frontend, build và 26/26 ca Chrome đồng bộ và nháp đạt. Bản ghép cục bộ ba PR đạt 553/553 ca backend tập trung.
- Mobile lần đầu đạt 61/62. Ở 390 px, ca lam-ro-va-khung-truyen hết 10 giây chờ danh sách dự án, ảnh ghi nhận “Đang mở dự án…”. Chạy lại toàn bộ với SQLite mới và cùng timeout.
- Lần chạy lại đạt 62/62, kể cả ca chờ ở 390 px. Chưa có trace khẳng định biến thể cụ thể của lượt Vertex trước. Giữ #824 mở chờ nghiệm thu staging.

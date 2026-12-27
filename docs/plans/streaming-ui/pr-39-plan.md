## Streaming UI 39 · Đối chiếu người nói câu cuối với danh sách nhân vật nối bằng liên từ

Refs #824

Nhánh `fix/stream-outline-closing-cast` → dev `56ea79928edb503fd8f02701725c88719b6ac27f`. PR 39 trước, PR 40 độc lập. Mỗi PR dưới 500 dòng, dự kiến 190. Dựa trên [nghiệm thu sau #848](https://github.com/thomasMinh1995/firstframe-ai/issues/824#issuecomment-8115349545). Mở nháp. Không merge. Không gọi Vertex hoặc đổi giới hạn, prompt hay production.

- Kiểm đầu vào dàn cảnh cuối do provider tạo cho bản nháp Vải đầu mùa. Chỉ thống nhất cách tách danh sách nối bằng liên từ khi có căn cứ phân biệt hai nhân vật từ tác giả. Kiểm tiếp ghép lời mẹ, kiểm thứ tự, bảo toàn cảnh, lời dẫn và người nói. Không tự thêm người, đoán bí danh hay chấp nhận trường hợp mơ hồ. Giữ kiểm tra nháp cũ khi quy tắc thay đổi.
- RED rồi GREEN với `python -m pytest -q tests/test_stream_closing_cast.py tests/test_outline_speaker_diagnostics.py`. Dự kiến cặp hợp lệ bị speaker_cast trên nền, sau sửa tương đương danh sách dùng dấu phẩy tới bước đánh giá. Thiếu tên, sai người, trùng hoặc không đủ chứng cứ vẫn chặn. Đối chứng dữ liệu giả cố định cùng đầu vào, 1 lượt mỗi ca, dừng tại kiểm dàn cảnh. Chạy `python -m pytest -q tests/test_*outline*.py tests/test_*scene*.py tests/test_*closing*.py tests/test_*cut*.py tests/test_draft*.py tests/test_screenplay_composition.py tests/test_stream_story_transition.py`. Chưa xác nhận phản hồi thật hoặc chất lượng Writer.

Cách ly SQLite tạm, dotenv tắt, không gọi mạng AI. Kỳ vọng toàn bộ ca hồi quy đạt. Cài npm ci theo lockfile, `cd frontend && pnpm typecheck && pnpm lint && pnpm test && pnpm build && git diff --check`, mobile 320/390, draft-tab-sync và draft-live. Tự review diff, check_pr và đợi CI. Giữ issue mở đến khi xác minh chuyển cảnh thật.

### Kết quả

- Với `python -m pytest -q tests/test_stream_closing_cast.py tests/test_outline_speaker_diagnostics.py tests/test_author_action_sequence.py --tb=short`, nền 56ea799 có 7 trượt và 63 đạt. Năm cách ghi cặp hợp lệ bị chặn ở speaker_cast. Ca trái lời dẫn cũng dừng ở đó, chưa kiểm tới speaker_cue. Chính sách 18 vẫn là cấu hình hiện hành trên nền. Sau sửa đạt 70/70. Các ca Vải đầu mùa dừng ngay trước đánh giá dàn cảnh bằng provider giả. Không sửa dữ liệu nguồn.
- Chỉ áp dụng cho cảnh cuối của danh sách mới trong lượt nháp có câu kết được giữ trước. Khi giới hạn tác giả chỉ rõ duy nhất một cặp, chuẩn hóa hai tên nối bằng “và”, “and” hoặc “&” thành danh sách có dấu phẩy trước khi kiểm. Giữ thứ tự và dấu tiếng Việt. Không suy ra tên từ hành động. Cặp mơ hồ, lời trích dẫn, sai tên và sai lời dẫn vẫn bị chặn trong bộ ca.
- Nâng author_scene_policy từ 18 lên 19. Nháp cũ đọc được, tiếp tục khi khác cấu hình trả 409, không gửi lại. Hoàn nguyên cùng phiên bản chính sách nếu cần.
- 4.526/4.526 ca backend liên quan đạt. Typecheck, lint, 53 bộ frontend, build, git diff --check và 62/62 ca mobile đạt. SQLite tạm và provider giả, tắt dotenv. Không có trace Vertex để xác nhận dạng danh sách thật đã bị chặn sau #848. Không sửa phần thiếu hành động đầu cảnh bếp trong Story plan.
- 17/17 ca Chrome với hai cờ sự kiện bật, gồm đồng bộ, giữ vị trí, giảm chuyển động và chuyển cảnh giả ở 320, 390 và 1280 px. Ca pending_turn sau Tab trên frontend nền lệch 0,14 px.

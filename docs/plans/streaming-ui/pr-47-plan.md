## Streaming UI 47 · Yêu cầu danh sách nhân vật khi sinh và sửa dàn cảnh có lời kết

Refs #824

Nhánh `fix/stream-outline-cast-repair` vào dev `8bd6859ee0fcf55bce55bef37ebb0309449e252f`. Độc lập, dự toán 210 dòng, tối đa 499 gồm cả tài liệu. [Biên bản staging](https://github.com/thomasMinh1995/firstframe-ai/issues/824#issuecomment-8138441693). Chỉ mở nháp. Không merge, triển khai, gọi Vertex hay thay đổi quota.

### Tiêu chí và cách kiểm

Dàn cảnh tự động có lời cuối phải yêu cầu trả trường characters ở cả lượt sinh và lượt sửa. Chỉ rõ trường cần sửa nếu trống. Phân biệt số tên qua các bước bằng số liệu đã lọc. Kiểm giữ cảnh hợp lệ, đúng người nói, không tự bổ sung người hay tăng lượt sửa. Chặn tiếp nếu thiếu bằng chứng.

Chạy `python -m pytest -q tests/test_stream_outline_cast_repair.py --tb=short` trên nền trước khi sửa, kỳ vọng đỏ vì schema còn cho phép bỏ danh sách và mục sửa chỉ vào action. Chạy lại sau sửa, yêu cầu toàn bộ ca đạt. Dùng tập phát triển xác định, provider giả, SQLite tạm mới mỗi lần. Không đánh giá chất lượng sinh thật. Kiểm hồi quy backend, frontend `pnpm typecheck && pnpm lint && pnpm test && pnpm build && git diff --check`, Chrome mobile, diff, check_pr, tự review và CI. Giữ #824 mở cho đến khi nghiệm thu chuyển cảnh trên staging.

### Thay đổi và giới hạn

- Với nháp tự động dạng danh sách có lời thoại cuối, schema yêu cầu characters ở từng cảnh ngay lần đầu và cả khi sửa. Giữ số cảnh và ràng buộc cắt trực tiếp. Parser vẫn chuyển dữ liệu bỏ sót vào luồng sửa có sẵn. Nếu thiếu danh sách ở cảnh cuối, mục speaker trỏ vào characters. Không suy đoán từ lời thoại, không thêm lượt gọi. Nếu lần sửa vẫn thiếu tên hoặc sai người thì chặn như cũ.
- Khi bật workflow tracing, outline_cast ghi ba hàng số theo thứ tự cảnh ở từng lần sinh. Hàng đầu đếm tên tách được từ kết quả đã parse, hàng hai sau chuẩn hóa cặp tên, hàng ba sau ghép cảnh đã kiểm. Lọc kích thước và kiểu, không chuyển tên hay nội dung cảnh vào trường mới. Chưa có trace để quy kết nguồn lỗi staging. Tăng outline_cast_policy lên 2. Bản cũ vẫn đọc được và không tiếp tục dưới cấu hình khác.
- RED ở 8bd6859e trên 5 ca ban đầu có 3 lỗi. Schema chỉ bắt buộc title và action, mục sửa trỏ vào action, thiếu số liệu. GREEN cùng kỳ vọng, mở rộng lọc dữ liệu sai và cắt trực tiếp. `python -m pytest -q tests/test_stream_outline_cast_repair.py tests/test_stream_closing_cast.py tests/test_outline_speaker_diagnostics.py tests/test_direct_cut_generation.py tests/test_workflow_trace.py tests/test_langfuse_export.py tests/test_targeted_outline_repair.py --tb=short` đạt 118/118 gồm kiểm đọc lại nháp chính sách 1.
- Hồi quy `python -m pytest -q tests/test_author*.py tests/test_draft*.py tests/test_*story*.py tests/test_*cut*.py tests/test_*plan*.py tests/test_performed_action_order.py tests/test_work_prerequisites.py tests/test_stream_closing*.py tests/test_staging_scene_evidence.py tests/test_*outline*.py tests/test_linked_motion.py tests/test_short_film*.py tests/test_scene*.py tests/test_workflow_trace.py tests/test_langfuse_export.py tests/test_gemini_provider.py tests/test_preserve_valid_scenes.py --tb=short` đạt 3.365/3.365 trước khi bổ sung hai ca kiểm cắt trực tiếp và chính sách cũ đã chạy trong bộ 118 ca. Có 7 cảnh báo Pydantic ở test_short_film_ending về dữ liệu thoại giả.
- Typecheck, lint, 53 bộ frontend, build và diff đạt. Chrome 159 với fixture ui_workspace_fixture.py và `pnpm test:browser:screenplay-mobile` đạt 62/62 ở 320 và 390 px. Không nạp .env, dùng dữ liệu tạm. Kết quả cục bộ chưa chứng minh chuyển cảnh thật hoặc chi phí Vertex.

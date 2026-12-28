## Streaming UI 49 · Tách chuyển biến khỏi đoạn kết khi hành động có mục đích

Refs #824

Nhánh `fix/stream-purpose-transition` vào dev `32db8906f9bee8a483ad1370e3bc8826d3ba08cd`. Độc lập, dự toán 240 dòng, tối đa 499 gồm tài liệu. [Nghiệm thu trước](https://github.com/thomasMinh1995/firstframe-ai/issues/824#issuecomment-8141952370). Mở nháp, không merge, deploy, gọi Vertex hoặc đổi quota.

### Tiêu chí và cách kiểm

Kiểm mục đích chuyến đi và điều chỉnh của tác giả khi chuyển biến nằm trong phần kết. Giữ nguyên phần mở và lựa chọn, trả dắt xe và kết quả về phần giữa. Giữ vào bếp, đặt đồ, xoa tay và lời mẹ đúng một lần. Không suy diễn khi sai người, vật, thứ tự, mục đích hoặc chỉ có ý định. Kiểm dữ liệu tới đánh giá và dàn cảnh. Chạy `python -m pytest -q tests/test_stream_story_purpose.py --tb=short`. RED dự kiến phần giữa vẫn chờ duyệt.

Yêu cầu toàn bộ ca đạt khi chạy lại. Dùng tập phát triển xác định, provider giả, SQLite tạm mới. Chạy `pnpm typecheck && pnpm lint && pnpm test && pnpm build && git diff --check`, Chrome mobile, suite liên quan, kiểm diff, check_pr, tự review và CI. Nếu ghép nhầm cảnh, làm mất nguồn hay phát sinh yêu cầu thừa, dừng và kiểm lại fixture. Có thể đề xuất PR hoàn tác về nền trên, kiểm lại dữ liệu và luồng đọc nháp trước phát hành. Giữ #824 mở để xác minh trên staging khi có ngân sách riêng.

### Sửa và kiểm chứng

- Khi phần kết chứa hành động chuyển biến, so sánh lựa chọn sau khi tách đúng hậu tố “để cân bằng”. Giữ câu tác giả nhìn thấy. Nếu mở đầu có mệnh đề mục đích hoặc dùng hậu tố mới, kiểm toàn bộ chuyến đi, vật mang theo, sự cố, người dừng xe và thứ tự. Đối chiếu người nhận với mong muốn gốc khi nêu mục đích. Chỉ chuyển hành động và kết quả khi xác minh được cả chỗ đặt vật lẫn lời chốt. Quy tắc không áp dụng cho mọi cách diễn đạt tự do.
- Đổi author_scene_policy từ 24 lên 25. Lượt cũ vẫn đọc được, không thể tiếp tục bằng cấu hình mới. Không đổi prompt, schema hoặc số lần gọi. Nếu hoàn tác cũng cần kiểm lại tính tương thích của lượt đã lưu.
- Tái hiện với dữ liệu dựng lại từ giao diện, chưa biết ranh giới trường trong phản hồi thật. Trước sửa 11/46 ca đỏ, sau sửa 46/46 đạt. Tự review phát hiện thêm bốn ca thiếu kiểm chứng ở biến thể không nêu mục đích, gồm sai vật, sai người, sai hướng và thừa hành động. Cả bốn đỏ trước khi siết đối chiếu, sau đó 50/50 đạt. Hai ca luồng tự động kiểm dữ liệu đã lưu tới đánh giá và yêu cầu dàn cảnh đầu tiên, hoặc dừng ở pending_turn khi thiếu chứng cứ. Giữ nguyên nguồn, không gọi Writer ở hai ca này.
- Hồi quy đạt 3.457/3.457, có 7 cảnh báo tuần tự hóa Pydantic trong test_short_film_ending.py. Lệnh từ backend là `python -m pytest -q tests/test_author*.py tests/test_draft*.py tests/test_*story*.py tests/test_*cut*.py tests/test_*plan*.py tests/test_performed_action_order.py tests/test_work_prerequisites.py tests/test_stream_closing*.py tests/test_staging_scene_evidence.py tests/test_*outline*.py tests/test_linked_motion.py tests/test_short_film*.py tests/test_scene*.py tests/test_workflow_trace.py tests/test_langfuse_export.py tests/test_gemini_provider.py tests/test_preserve_valid_scenes.py --tb=short`.
- Typecheck, lint, 53 bộ frontend, build và diff đạt. Chrome 159 với fixture ui_workspace_fixture.py và `pnpm test:browser:screenplay-mobile` đạt 62/62 ở 320 và 390 px. Không nạp .env, dùng dữ liệu tạm. Kết quả cục bộ chưa chứng minh chuyển cảnh thật hoặc chi phí Vertex.

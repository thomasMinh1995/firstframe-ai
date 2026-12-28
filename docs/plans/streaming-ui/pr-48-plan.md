## Streaming UI 48 · Giữ hành động vào cảnh cuối khi phần giữa đã có chuyển biến

Refs #824

Nhánh `fix/stream-story-entry-evidence` vào dev `8bd6859ee0fcf55bce55bef37ebb0309449e252f`. Độc lập, dự toán 260 dòng, tối đa 499 gồm cả tài liệu. [Biên bản staging](https://github.com/thomasMinh1995/firstframe-ai/issues/824#issuecomment-8138441693). Chỉ mở nháp. Không merge, triển khai, gọi Vertex hay thay đổi quota.

### Tiêu chí và cách kiểm

Khi phần giữa có lựa chọn và kết quả, phần kết chỉ còn câu chốt, giữ nguyên đoạn vào cảnh hai trong nguồn nếu thứ tự, chủ thể và lời thoại khớp. Không thêm trùng hoặc bịa hành động. Kiểm mâu thuẫn, trường đã khóa và trường hợp cần tác giả duyệt.

Chạy `python -m pytest -q tests/test_stream_story_entry.py --tb=short` trên nền trước khi sửa, kỳ vọng đỏ vì phần kết bỏ qua đặt đồ và xoa tay. Chạy lại sau sửa, yêu cầu toàn bộ ca đạt. Dùng tập phát triển xác định, provider giả, SQLite tạm mới mỗi lần. Không đánh giá chất lượng sinh thật. Kiểm hồi quy backend, frontend `pnpm typecheck && pnpm lint && pnpm test && pnpm build && git diff --check`, Chrome mobile, diff, check_pr, tự review và CI. Giữ #824 mở cho đến khi nghiệm thu chuyển cảnh trên staging.

### Thay đổi và giới hạn

- Chỉ xét nhánh tiếng Việt có quyết định thay cách làm, kết quả đã có, chỉ dẫn chuyển biến, thứ tự đặt đồ và một lời chốt. Đối chiếu phần mở, lựa chọn, kết quả và trạng thái đồ vật với nguồn trước khi dùng lại nguyên đoạn vào cảnh cuối. Xử lý kết quả ở trường riêng, cùng trường hoặc bị nhắc lại. Không đưa việc đặt đồ lên đường và không thêm lại lời mẹ.
- Yêu cầu chủ thể, cặp nhân vật, người nói và điểm dừng tương ứng. Giới hạn phần theo sau việc đặt đồ ở một động tác xoa trong nguồn. Không thay phần đã khóa. Nếu thiếu bằng chứng trong nhánh này, giữ yêu cầu tác giả duyệt trước khi đánh giá và dàn cảnh. Các cách diễn đạt ngoài nhóm đã kiểm có thể cần duyệt. Tăng author_scene_policy lên 24, kiểm bản 23 vẫn đọc được.
- RED ở 8bd6859e trượt 28/29 ca. Thiếu đoạn đặt đồ và xoa tay trong cả sáu cách chia trường hoặc không dừng khi có mâu thuẫn. Kiểm thêm phát hiện năm ca chưa chặn chuỗi hành động thừa hoặc tên mâu thuẫn, đã siết điều kiện và kiểm lại. GREEN 36/36 gồm tên, bối cảnh khác, Unicode và hai ca chạy nháp với provider giả. Kiểm bản lưu, nội dung tới đánh giá, dàn cảnh, chặn khi thiếu bằng chứng và nguồn không đổi.
- Hồi quy `python -m pytest -q tests/test_author*.py tests/test_draft*.py tests/test_*story*.py tests/test_*cut*.py tests/test_*plan*.py tests/test_performed_action_order.py tests/test_work_prerequisites.py tests/test_stream_closing*.py tests/test_staging_scene_evidence.py tests/test_*outline*.py tests/test_linked_motion.py tests/test_short_film*.py tests/test_scene*.py tests/test_workflow_trace.py tests/test_langfuse_export.py tests/test_gemini_provider.py tests/test_preserve_valid_scenes.py --tb=short` đạt 3.390/3.390, có 7 cảnh báo Pydantic ở test_short_film_ending về dữ liệu thoại giả.
- Typecheck, lint, 53 bộ frontend, build và diff đạt. Chrome 159 với fixture ui_workspace_fixture.py và `pnpm test:browser:screenplay-mobile` đạt 62/62 ở 320 và 390 px. Không nạp .env, dùng dữ liệu tạm. Kết quả cục bộ chưa chứng minh chuyển cảnh thật hoặc chi phí Vertex.

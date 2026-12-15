## Phát triển phần thân theo thời lượng đã chốt

Refs #297 · `fix/develop-screenplay-beats-within-scene-time` → dev `2e1b999cd16f4b6e64a2974aca85560be5958a0c` · Dự kiến 450 dòng.

Chuyển thời gian dư ở nhịp kẹt tức thì sang thao tác có thể diễn. Giữ nguyên tổng thời lượng, thứ tự và điểm dừng. Cho phép đổi cách cầm khi chính người đó vừa giữ vật, và phản ứng nhìn theo người cùng cảnh. Yêu cầu dàn cảnh ghi đúng bộ phận được kéo ở từng lần. Chặn việc kéo nắp thay cho con trượt trước Writer.

- `python -m pytest -q tests/test_scene_performance_budget.py tests/test_duration_writer.py tests/test_scene_development.py`. 35/85 bài mới trượt trên dev. Sau sửa đạt 85/85, 161 bài theo lệnh trên, 593 bài liên quan. Backend đạt 3.019 bài, bỏ qua một bài lịch sử, 7 cảnh báo.
- Checkout riêng, tắt dotenv, dữ liệu và SQLite tạm. Frontend đạt `pnpm typecheck && pnpm lint && pnpm test && pnpm build && git diff --check`. Kiểm luồng kịch bản ở 320 và 390 px đạt 50/50.
- Phát lại hai ứng viên từ #460 trên cùng đầu ra với yêu cầu mới. Cả hai bị chặn đúng trước Writer. Đo thoại ngoại tuyến và ước hành động trên phản hồi cũ cho khoảng 58–98 giây và 55–102 giây, đều dưới đích 120–180 giây. Ca hai đã bỏ lời dẫn trùng theo #465 trong mô phỏng. Chưa có PDF mới, giữ #297 mở.
- Kiểm `git diff --check origin/dev...HEAD` và `git diff --numstat origin/dev...HEAD`. Tổng 391 dòng thay đổi (thêm 363, xóa 28). Soát diff GitHub và CI ở đúng head trước khi squash.

Closes #351

## Phạm vi
- `fix/preserve-writer-context-and-duration` → `dev` tại `177e3a991d8ec9966187d452c7510df1c9d9848c`. 325 dòng thêm và xóa, dự toán 465.
- Giảm độ phức tạp schema gửi Gemini, giữ kiểm 200 khối cục bộ. Hash schema theo dữ liệu gửi thực tế. Đo byte đầu vào, chỉ dẫn và schema trước/sau thu gọn. Giữ yêu cầu tác giả, nhịp nối và cảnh đích.
- Giữ cảnh đã qua kiểm và nhịp nối khi đề xuất lại cùng số cảnh, kiểm toàn bộ sau ghép. Báo đồng thời lỗi người nói và mốc khác. Nhận diện thêm biến thể hành động, lặp không dấu và thao tác chưa diễn ra.

## Bằng chứng
- RED 6 lỗi trên baseline ở tests/test_staging_writer_handoff.py. GREEN 121 ca với `python -m pytest -q tests/test_staging_writer_handoff.py tests/test_writer_scene_budget.py tests/test_screenplay_duration.py tests/test_outline_cut_handoff.py tests/test_scene_evidence.py tests/test_gemini_provider.py tests/test_scene_suggestions.py`.
- `python -m pytest -q` từ backend đạt 1315, bỏ qua 1 hợp đồng lịch sử. SQLite tạm, dotenv tắt. Frontend `npm ci`, `pnpm typecheck && pnpm lint && pnpm test && pnpm build && git diff --check` đạt 37 bộ. Mobile 320 và 390 px qua 48/48.
- Tái hiện lỗi Gemini 400 với cùng ba hash. Chỉ bỏ maxItems ở blocks cho 200, qua kiểm gốc. Đo 12.704 → 7.514 byte. Kiểm A3 riêng có trạng thái nối dựng từ mốc trước, 3.412 byte và đủ 5 mã diễn xuất qua Gemini miễn phí. Kiểm nhãn 120/150/180 giây tới PDF.
- Giới hạn nhận diện ngôn ngữ theo mẫu. Chưa xác nhận toàn luồng release mới, thời lượng diễn thử và chất lượng theo metric v1, theo dõi ở #352, #353.

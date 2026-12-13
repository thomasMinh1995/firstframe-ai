Closes #350

## Phạm vi
- `fix/validate-scene-order-and-cut-evidence` → `dev` tại `f1acb7c679a607dbeb3c7c6cb95a7fc1c49b3df9`. 264 dòng thêm và xóa, dự toán 470.
- Kiểm tiền đề, chủ thể, thứ tự, hành động sớm ở cảnh trước hoặc nhịp nối và chuyển động trước khi dừng. Dùng chung bước kiểm cho đề xuất, chỉnh sửa, tạo nháp tự động và mở Writer.
- Đòi đúng yêu cầu và dẫn chứng nguyên câu trong cảnh. Tách lỗi schema của provider, cảnh báo chưa xác minh và vi phạm bị chặn. Giữ prompt và schema.
- Giới hạn ở các cấu trúc tiếng Việt tường minh. Có thể bỏ sót diễn đạt khác, đại từ hoặc hiểu nhầm hành động có cùng tên. Báo lỗi đầu tiên để sửa từng lượt.

## Kiểm chứng
- RED trên dev với 9 ca sai người, đảo thứ tự, lặp, thiếu tiền đề, dừng và trích sai. Bổ sung ca mục tiêu bị coi là hành động, chuyển cảnh và API bảo toàn bản lưu.
- GREEN từ backend với `python -m pytest -q tests/test_scene_evidence.py tests/test_outline_cut_handoff.py tests/test_outline_replay.py` đạt 74. `python -m pytest -q` đạt 1301, bỏ qua 1 hợp đồng lịch sử.
- Từ frontend chạy `pnpm typecheck`, `pnpm lint`, `pnpm test` (37 bộ), `pnpm build`, `pnpm test:browser:screenplay-mobile` (48/48, 320 và 390 px). `git diff --check` sạch.

## Metric v1
Phát lại ngoại tuyến bằng prepare, scene_data và outline_cut_problem trên ba đầu vào #349. Dùng cut_instructions làm ràng buộc, giữ thứ tự và nhịp nối. Đối chiếu từng vị trí với phiếu đọc riêng.
- A cảnh 2 câu 6 thiếu hành động bắt đầu trước khi dừng.
- B lượt 1 cảnh 1 câu 5 thiếu chuyển động trước khi dừng.
- B lượt 2 cảnh 1 câu 9 thực hiện sớm thao tác của cảnh 2.
- Gemini lưu sẵn hợp schema 3/3, phát hiện 0/3. Bộ kiểm chặn đúng 3/3, cho qua đối chứng hợp lệ 1/1. Mỗi bản ghi Langfuse đã lưu khớp 5/5 hash đầu vào, prompt, schema, phản hồi thô và đã phân tích. Không gọi lại model hay tạo trace mới. Kết quả chỉ đo bước kiểm dàn cảnh.

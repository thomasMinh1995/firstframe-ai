# Streaming UI 37 · Nhận diện chỉ dẫn và hành động gộp trong Story plan

Refs #824

Nhánh `fix/stream-story-instruction-choice` vào `dev`, nền `a5c5e518c7c679efd90bae81f79ad04b768b857f` sau #844 và #846. [Nghiệm thu #844](https://github.com/thomasMinh1995/firstframe-ai/issues/824#issuecomment-8111878441) dừng ở 3/8. Dự toán 220–350 dòng, tối đa 499.

## Phạm vi và thứ tự

- Tái hiện riêng và kết hợp phần mở chép nguyên yêu cầu cảnh một và câu gộp nhiều hành động. Dùng Vải đầu mùa 120 giây cùng ca đối chứng khác, không suy đoán dữ liệu thô của Vertex.
- Khi thiếu chuyển biến hoặc chỉ lặp lựa chọn, phân biệt chỉ dẫn với diễn biến thật. Chỉ lấy lại phần mở từ nguồn khi xác nhận được người và hành động ban đầu. Kiểm hai hành động liền kề cùng chủ thể, vật và thứ tự. Tránh nhắc lại hành động, giữ đúng kết quả, vị trí đặt vật và câu kết.
- Không tự tiếp tục khi có mâu thuẫn, phủ định, sai người, sai vật, đảo thứ tự, thiếu mốc, điểm cắt hoặc nguồn mơ hồ. Không thay chuyển biến hợp lệ hay nội dung khóa. Kiểm tương thích nháp cũ, bản đã lưu và dữ liệu gửi tới dàn cảnh, không sửa nguồn.
- Chỉ kiểm ngoại tuyến với provider giả, SQLite tạm, tắt dotenv. Không đụng giao diện, prompt, model, quota hoặc staging. Giữ #824 mở chờ nghiệm thu chuyển cảnh và theo dõi lại trên staging sau khi có quyền riêng.

## Kiểm chứng

Từ backend chạy `python -m pytest -q tests/test_stream_story_transition.py` trước và sau sửa. Đỏ khi ca đủ bằng chứng còn bị yêu cầu duyệt, xanh khi qua đánh giá tới dàn cảnh và các ca thiếu bằng chứng vẫn dừng. Chạy thêm `python -m pytest -q tests/test_author*.py tests/test_draft*.py tests/test_*story*.py tests/test_*cut*.py tests/test_*plan*.py tests/test_performed_action_order.py tests/test_work_prerequisites.py tests/test_stream_closing_gesture.py tests/test_staging_scene_evidence.py`. Từ frontend chạy `pnpm typecheck && pnpm lint && pnpm test && pnpm build && git diff --check`, kiểm mobile 320/390 px và hai suite draft-tab-sync, draft-live trên localhost. Kiểm diff, liên kết, tự review, CI trên head cuối.

## Kết quả kiểm tra cách ly

- Cùng bộ cuối `tests/test_stream_story_transition.py` trên checkout sạch `a5c5e518c7c679efd90bae81f79ad04b768b857f` chỉ thay tệp test có 13 trượt và 112 đạt. Phần mở vẫn là chỉ dẫn hoặc phần thân còn câu hỏi, kể cả ca tích hợp. Bản sửa đạt 125/125. Kiểm thêm ca âm khi tự review để loại nhầm địa điểm, chủ thể, phủ định và lặp hành động.
- Chỉ phục hồi khi phần mở chép trọn chỉ dẫn tương ứng hoặc có mốc đã xác nhận. Với câu gộp, kỳ vọng đúng hai câu liền kề của nguồn, nối bằng “sau đó” hoặc “rồi”. Chỉ chấp nhận mục đích khắc phục khi có căn cứ. Nếu phần mở đã có bước chuẩn bị, chỉ giữ lựa chọn trong thân trước chuyển biến. Giữ các hành động của đoạn kết ở cảnh sau. Diễn đạt ngoài phạm vi vẫn cần tác giả duyệt.
- Fixture tích hợp xác nhận bản có căn cứ tới đánh giá một lần rồi gửi đúng bản lưu tới dàn cảnh một lần. Chủ động dừng provider giả tại đây. Trường hợp chưa quyết định giữ `pending_turn` và không gọi các bước sau. Không sửa nguồn. Tăng `author_scene_policy` 16 → 17. Nháp cũ vẫn đọc được, không tiếp tục bằng cấu hình khác, kiểm 409 và số lần gọi không đổi.
- Hồi quy backend đạt 1.646/1.646 ca với SQLite tạm. Frontend đạt typecheck, lint, 53 bộ test, build và diff. Chrome 159 trên localhost đạt 62/62 mobile ở bản đầu và 17/17 ca đồng bộ, luồng nháp trên cả hai bản. Kiểm bàn phím, focus, giữ vị trí, chuyển cảnh, tràn ngang và giảm chuyển động bằng fixture.
- Tự review `34a9eb7` phát hiện có thể mất hành động đặt đồ bắt buộc hoặc ghép sai khi dấu tiếng Việt được mã hóa tách rời. Chín ca bổ sung trượt trên bản đầu, một ca trượt khi hành động đi kèm bị cấm. Đã kiểm cả ba phần trước khi ghép và giữ yêu cầu duyệt nếu không thể đưa vào hành động được chốt. Chuẩn hóa để so khớp, giữ nguyên chữ nguồn.
- Chưa có lượt Vertex mới hoặc bằng chứng Writer thật. Cần nghiệm thu lại #824 trên staging sau merge và khi được cấp ngân sách. Không kết luận chất lượng sinh từ mô phỏng.

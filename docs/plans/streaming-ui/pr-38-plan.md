# Streaming UI 38 · Tách chuyển biến khỏi đầu phần kết Story plan

Refs #824

Nhánh `fix/stream-story-ending-turn` vào `dev`, nền `5f39446bd98ddd118fa35c834b6e3f57be4309e0` sau #847 và #845. [Nghiệm thu sau #847](https://github.com/thomasMinh1995/firstframe-ai/issues/824#issuecomment-8112539046) dừng ở 3/8. Dự toán 230–360 dòng, tối đa 499.

## Mục tiêu và thứ tự

- Tái hiện ngoại tuyến trường hợp phần kết chứa cả chuyển biến của cảnh trước và hành động ở cảnh sau. Dùng Vải đầu mùa 120 giây và ca đối chứng khác. Đây là mô phỏng từ nội dung hiển thị, không có phản hồi thô của Vertex.
- Chỉ tách khi phần thân thiếu chuyển biến hoặc lặp lựa chọn và có bằng chứng duy nhất trong nguồn. Kiểm người, hành động, kết quả, vị trí và thứ tự. Giữ phần mở, lựa chọn, hành động vào bếp, đặt vải, xoa tay, một lần kéo ghế và đúng lời mẹ. Không thêm hành động sau điểm cắt.
- Giữ yêu cầu duyệt khi mơ hồ, phủ định, đổi người, đổi vật, đảo thứ tự, lặp, vượt điểm cắt hoặc thiếu căn cứ. Không thay chuyển biến hợp lệ hoặc mốc khóa. Không sửa nguồn. Kiểm nháp cũ và bản thực sự được gửi tới đánh giá và dàn cảnh.
- Chỉ kiểm cách ly với SQLite tạm, dotenv tắt, provider giả. Không đổi model, prompt, UI, quota hoặc môi trường triển khai. Giữ #824 mở chờ kiểm chuyển cảnh với Writer thật khi có quyền riêng.

## Kiểm chứng

Chạy từ backend `python -m pytest -q tests/test_stream_story_transition.py` trước và sau sửa. Đỏ khi bản đủ căn cứ vẫn có câu hỏi trong thân, xanh khi chuyển biến nằm đúng một lần ở phần thân, kết giữ nguyên hành động tác giả, ca thiếu bằng chứng vẫn dừng. Kiểm thêm `python -m pytest -q tests/test_author*.py tests/test_draft*.py tests/test_*story*.py tests/test_*cut*.py tests/test_*plan*.py tests/test_performed_action_order.py tests/test_work_prerequisites.py tests/test_stream_closing_gesture.py tests/test_staging_scene_evidence.py`. Từ frontend chạy `pnpm typecheck && pnpm lint && pnpm test && pnpm build && git diff --check`, kiểm mobile 320/390 px, draft-tab-sync và draft-live. Kiểm diff, liên kết, tự review và theo dõi CI trên head cuối.

## Kết quả cách ly

- Bộ cuối `tests/test_stream_story_transition.py` trên checkout `5f39446bd98ddd118fa35c834b6e3f57be4309e0` chỉ thay tệp test có 12 trượt và 186 đạt. Ca đủ điều kiện còn yêu cầu duyệt, kể cả kiểm tích hợp. Có thêm ca lời kết sai bị lọc khiến chuyển biến được phục hồi khi chưa đủ căn cứ. Sau sửa đạt 198/198.
- Chỉ tách khi có hành động ban đầu, lựa chọn khớp, kết quả hiện rõ, chủ thể và quan hệ giữa hai cảnh được xác nhận. Đối chiếu toàn bộ đoạn gộp, gồm biến thể nối kết quả bằng “với” và lược chủ thể sau “rồi”, hoặc hai câu đúng nguồn. Chuyển nguyên câu tác giả về thân và giữ câu vào bếp cùng lời kết theo nguồn. Mục đích ngắn “để cân bằng lại” không tự chứng minh chuyển biến. Không suy diễn các cách nói ngoài phạm vi.
- Đã bổ sung ca đối chứng khi tự review về sai người, phủ định, lặp cử chỉ, mâu thuẫn ở phần mở, thay câu kết, ranh giới không rõ và dấu tiếng Việt tách rời. Không chèn thêm khi đã có chuyển biến riêng. Khi thiếu căn cứ, giữ yêu cầu tác giả duyệt.
- Fixture tích hợp kiểm đúng một lần đánh giá rồi bàn giao đúng bản lưu cho lần gọi dàn cảnh đầu tiên. Chủ động dừng provider giả ở đó. Ca không xác nhận vẫn chờ ở `pending_turn`, không đánh giá hay gửi sang dàn cảnh. Nguồn không đổi. Tăng `author_scene_policy` từ 17 lên 18. Nháp cũ vẫn đọc được, kiểm tiếp tục trả 409 khi cấu hình khác và không có lần gọi mới.
- Hồi quy backend đạt 1.720/1.720 ca với SQLite tạm. Typecheck, lint, 53 bộ frontend, build và diff đạt. Chrome 159 trên localhost đạt 62/62 mobile và 17/17 ca đồng bộ, luồng nháp. Kiểm bàn phím, focus, giữ vị trí, chuyển cảnh và giảm chuyển động bằng fixture.
- Chưa kiểm phản hồi Vertex mới hoặc Writer trên staging. Cần quyền riêng để squash và nghiệm thu. Hoàn nguyên cả quy tắc và phiên bản cấu hình nếu cần.

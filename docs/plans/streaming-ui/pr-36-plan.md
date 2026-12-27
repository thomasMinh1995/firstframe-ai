# Streaming UI 36 · Giữ chuyển biến đã được tác giả xác nhận trong phần thân

Refs #824

Nhánh `fix/stream-story-middle-turn` vào `dev`, nền `21aadc298c0e38a03fb3e9905337a6b4729d2d8c` sau #842. [Lượt staging sau #840](https://github.com/thomasMinh1995/firstframe-ai/issues/824#issuecomment-8111141377) dừng ở 3/8. Dự toán 260–390 dòng, tối đa 499.

## Phạm vi và tiêu chí

- Kiểm ngoại tuyến phần ghép Story plan tiếng Việt ở Vải đầu mùa 120 giây và ca đối chứng. Thông báo giao diện gộp nhiều nguyên nhân. Không suy luận phản hồi thô của Vertex.
- Khi trường chuyển biến rỗng hoặc chỉ lặp lựa chọn, tìm hành động thay thế và kết quả đã được chốt trong nguồn. Đối chiếu đúng người, thứ tự, hành động cũ và mới, kết quả và giới hạn cảnh. Giữ nguyên chữ của tác giả, không sinh thêm, không lặp, không đổi câu kết hoặc tự nhận bản nháp.
- Giữ yêu cầu tác giả duyệt khi chưa có đủ bằng chứng, có phủ định, giả định, mâu thuẫn, nhầm người, chạm câu kết hoặc điểm cắt. Giữ nguyên mốc khóa và chuyển biến hợp lệ. Kiểm bản đã lưu, bàn giao cho dàn cảnh, bảo toàn nguồn và tương thích lượt cũ.
- Đỏ nếu nháp có đủ bằng chứng vẫn dừng ở `pending_turn`. Xanh khi nháp đó tới dàn cảnh với hành động đã xác nhận và ca thiếu bằng chứng vẫn dừng. Giữ #824 mở chờ kiểm Writer trên staging.

## Cách kiểm

- Backend dùng SQLite tạm riêng, tắt dotenv, provider giả. Chạy `python -m pytest -q tests/test_stream_story_transition.py`, kiểm hồi quy các bộ Story plan, tác giả, nháp và toàn bộ backend qua CI.
- Frontend chạy `pnpm typecheck && pnpm lint && pnpm test && pnpm build && git diff --check`, mobile 320 và 390 px, SI-03 `node tests/draft-tab-sync.browser.cjs` và `node tests/draft-live.browser.cjs` với sự kiện nháp bật trên localhost. Kiểm riêng diff, tự review và CI trên head cuối. Không đổi giao diện, prompt, model hoặc quota. Không gọi Vertex hay deploy.

## Kết quả kiểm tra cách ly

- Trước khi sửa, 5/32 ca trượt vì phần thân vẫn có yêu cầu duyệt. Chạy lại bộ cuối với cùng lệnh trên checkout sạch `21aadc2` chỉ thêm file test, 6 ca trượt và 50 đạt. Khi tự review, 5 ca bổ sung trượt trên `8ad64cc` vì điểm cắt ở ý tưởng hoặc hành động nối sau kết quả. Đã giới hạn ở hành động được chốt và trạng thái đang thấy, giữ yêu cầu duyệt khi mơ hồ. Trên bản cuối, 56/56 đạt. Đây là mô phỏng từ nguồn và nội dung hiển thị, không có dữ liệu thô để xác nhận nhánh xử lý của Vertex lần trước.
- Giới hạn ở yêu cầu rõ trong cảnh đầu theo mẫu “giữ [trọn] chuyển biến từ … sang … và kết quả …”. Cần một hành động mới duy nhất trong ý tưởng, cùng người thực hiện, mốc ban đầu trong phần mở và lựa chọn liền trước khớp phần thân. Ví dụ Huy dắt xe đi bộ, bánh trước lăn thẳng. Chỉ khôi phục câu đặt đồ trước lời thoại khi vị trí, người, vật, nơi đặt và thứ tự được nguồn xác nhận. Không thay chuyển biến hợp lệ của model.
- Đã bổ sung kiểm tra sau khi phát hiện các ca dễ nhận nhầm về người, vật, nơi đặt, lặp cử chỉ và điểm cắt. Nháp đủ căn cứ chuyển đúng một lần qua đánh giá rồi gửi đúng bản lưu tới dàn cảnh. Chủ động dừng provider giả tại yêu cầu dàn cảnh đầu tiên. Ca chưa quyết định giữ `pending_turn` và không gọi đánh giá, dàn cảnh hoặc Writer. Nguồn không đổi.
- Nâng `author_scene_policy` từ 14 lên 15 vì kết quả ghép từ cùng phản hồi có thể khác. Nháp cũ vẫn đọc được, lượt có cấu hình không tương thích không được tự tiếp tục bằng quy tắc mới. Đã kiểm trả 409, không gửi thêm và không sửa bản cũ.
- Backend đạt 1.575 ca kể cả bộ mới qua `python -m pytest -q tests/test_author*.py tests/test_draft*.py tests/test_*story*.py tests/test_*cut*.py tests/test_*plan*.py tests/test_performed_action_order.py tests/test_work_prerequisites.py tests/test_stream_closing_gesture.py tests/test_staging_scene_evidence.py` với SQLite tạm riêng. Typecheck, lint, 53 bộ frontend, build, diff đạt. Chrome 159 trên localhost đạt 62/62 mobile trên bản đầu và 17/17 ca đồng bộ, luồng nháp với giảm chuyển động. Kiểm Page Up, Tab, Space, Enter, tiêu điểm và tràn ngang.
- Không có lượt Vertex mới. Chưa kiểm Writer thật, chi phí hay chất lượng trên staging. Cần nghiệm thu sau merge với ngân sách riêng. Muốn quay lại cần hoàn nguyên cả thay đổi ghép và phiên bản quy tắc.

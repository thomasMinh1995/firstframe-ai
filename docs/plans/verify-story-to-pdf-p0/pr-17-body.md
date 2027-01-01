Refs #356
Refs #725
Refs #353

## Phạm vi

Nhánh `fix/critic-quote-and-obstacle` vào dev, nền `9741b083b83d15d754a0d14c62f2067b38a541bd`. Xem [mục 18](plan.md). Kiểm thử tập trung trong backend với `python -m pytest -q tests/test_critic_next_action.py tests/test_attempt_obstacle_repair.py tests/test_gemini_outline_limit.py tests/test_obstacle_timing.py tests/test_critic_card_label.py tests/test_critic_address_grounding.py --tb=short`.

## Bằng chứng ngoại tuyến

- Trên nền, phản hồi ca 06 từ `49aaf021` dừng ở `invalid_quote`. Trích dẫn đầu khớp thẻ chính, trích dẫn sau khớp thẻ kế tiếp và chỉ là một phần của ràng buộc. Gemini đề nghị thay đoạn chính bằng chính hành động đã có ngay sau đó.
- Khi hai thẻ bao quanh khớp trọn ràng buộc theo đúng thứ tự, chỉ dẫn nguồn và nhãn đều xác minh được, bản hiển thị hỏi tác giả có giữ bước trung gian hay không. Giữ một đích chính, không đưa ra đề xuất thay thế, không tự đánh giá đạt. Phản hồi gốc không đổi. Sai người, sai vị trí, yêu cầu chuyển ngay, thiếu nguồn hoặc dấu hiệu đề xuất không an toàn vẫn bị chặn.
- Đối chiếu 16 bản ghi ca 02, 04, 06 ở dạng thô và đã xác thực. Loại 3 bản lệch khóa trước khi dùng phản hồi. Trong 13 bản khớp, chỉ ca 06 mới đổi kết quả. 11 bản khác giữ nguyên nội dung và đích sửa, 1 bản ca 04 vẫn bị chặn do thiếu bằng chứng xưng hô.
- Với dàn cảnh, khi chưa xác định được lần thử hoặc tác động sau đó, hệ thống trước đây chỉ gửi điểm dừng hoặc yêu cầu kiểm tra chung. Cả hai lần kiểm đã lưu đều nhận hướng dẫn thứ tự mới khi dựng lại phản hồi sửa. Lượt đầu vẫn chặn cả hai cảnh, lượt sau chỉ chặn cảnh 1. Không gửi lại phản hồi cũ cho yêu cầu đã đổi.
- Kiểm thử bằng dịch vụ giả xác nhận chỉ có một lượt sửa. Giữ cảnh 2 đã đạt, nhận cảnh 1 khi có đủ tác động sau lần thử và vẫn từ chối thứ tự sai. Chính sách sửa dàn cảnh tăng từ 3 lên 4, nháp theo chính sách cũ không tự nối.
- Tập trung tăng từ 107/115 lên 115/115 trên Python 3.13, với SQLite tạm, tắt dotenv và chặn mạng. Ruff không thêm cảnh báo trên sáu tệp Python. Frontend dùng `npm ci --offline` rồi `pnpm typecheck && pnpm lint && pnpm test && pnpm build && git diff --check`, đạt 64 bộ kiểm thử và build.
- Hồi quy backend trên 110 tệp liên quan bằng `python -m pytest -q -n 3 --dist=worksteal --tb=short`. Lượt đầu đạt 4.953/4.954. Mẫu mới của `test_single_retry_preserves_the_other_scene_and_still_requires_impact[True]` thiếu chủ sở hữu vật cản nên bị từ chối. Bổ sung chủ sở hữu vào mẫu hợp lệ, giữ nguyên điều kiện kiểm tra. Chạy lại riêng tệp này đạt 7/7 và cả sáu tệp tập trung đạt 115/115 ở cả chế độ tuần tự và song song.
- Playwright mobile đạt 62/62 trên localhost, gồm 31/31 ở 320 px và 31/31 ở 390 px. Dùng cổng riêng 13725 và 18725 với SQLite tạm và dịch vụ giả.
- Chưa chạy lại staging, không gọi Gemini, giữ nguyên billing. Cần báo trước khi nghiệm thu lại ca 06. Chưa xác nhận phản hồi mới của Gemini, bước viết kịch bản hay xuất PDF cho ca này.

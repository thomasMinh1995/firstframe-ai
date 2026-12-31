## Mục tiêu

Refs #356, #353. Nhánh `fix/critic-linked-references` vào `dev`. Nền `3696028cf072173302d26a0c749e8b6625e33283`. Dự kiến 120–230 dòng.

Xử lý nhận xét Gemini kèm cả số thẻ, mã thẻ và mã ràng buộc. Chỉ chuyển tham chiếu đã kiểm chứng sang nhãn đọc được, giữ nguyên dữ liệu gốc và bộ kiểm xuất bản. Không đổi prompt, schema hay số lượt gọi.

## Kiểm tra

Theo [kế hoạch phần 14](plan.md). Chạy `python -m pytest -q tests/test_critic_linked_references.py` trước và sau sửa. Kiểm đúng nguồn, bảo toàn phản hồi và chặn tham chiếu mâu thuẫn. Phát lại ngoại tuyến, kiểm backend, frontend và mobile trong môi trường cách ly. Nghiệm thu staging cần xác nhận riêng.

## Kết quả ngoại tuyến

- Trước sửa, hai kiểm thử tiếng Việt và tiếng Anh trượt với `invalid_card`. Sau sửa, 15/15 đạt, kể cả 13 trường hợp cần từ chối. Bộ kiểm Critic và quyết định tác giả đạt 710/710.
- Khớp khóa yêu cầu của 8 phản hồi trên cả hai dạng dữ liệu gốc và chuẩn hóa. Ca 06 giữ nguyên nhận xét chưa đạt, một đích sửa, trích dẫn và ràng buộc. Không có mã nội bộ trong lời nhận xét hoặc đề xuất. Bốn phản hồi cũ ca 02 giữ lần lượt 2, 2, 3 và 2 nguồn.
- Ba mẫu độc lập với Gemini Developer trả 200, 200 và 503. Billing tắt. Chưa nghiệm thu lại trên staging. Chưa kết luận về chất lượng dàn cảnh hay PDF.

Đối chiếu từ a28ed08c tới 3696028c chỉ có thay đổi tài liệu. Bộ backend đạt 11.688 kiểm thử, bỏ qua một bộ hợp đồng lịch sử và có bảy cảnh báo Pydantic. Frontend qua typecheck, lint, 63 bộ kiểm thử và build. Kiểm tra đọc nguồn ở 1440, 390 và 320 px đạt cả sáu lượt.

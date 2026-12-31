# PR 3 · Chuyển kết quả kiểm dàn cảnh sang Writer

Refs #801. fix/semantic-outline-handoff → dev tại 391579d2d47ac7668b90c5ec1121116b6bdabfd2 sau #961.
Nền PR cập nhật 3ffe0ec230fb27df6983d188ba40dd3277b86cc6 sau #960 chỉ đổi tài liệu.
Nền cuối e756f9008e3506a361fae1b1ee76077aadbdca9c sau #962 cập nhật policy 36. Diff mã PR 3 giữ nguyên, đối chiếu lại cả hai bộ ca.
Dự toán 320–480 dòng. Chỉ thử offline. Không đổi mặc định, provider, ngân sách, retry hay số lần sửa.

1. Khóa lại 30 ca phát triển và 10 bản phát lại của PR 1. So sánh nguyên kết quả trước và sau.
2. Từ backend chạy PYTHON_DOTENV_DISABLED=1 python -m pytest -q tests/test_semantic_handoff.py.
   RED khi dàn cảnh chưa rõ chủ thể bị chặn trước lượt review. GREEN khi có PASS đúng câu và đúng yêu cầu.
3. Chỉ hoãn kết luận chưa đủ căn cứ ở đầu vào. Giữ các lỗi xác định, kiểm nội dung Writer mới độc lập.
   Kiểm lại ở checkpoint và sau 503, dừng nếu khác nguồn, chính sách, cảnh hoặc bằng chứng.
4. Chạy hồi quy draft, Writer, phục hồi, PDF, kiểm frontend và mobile. Dừng sau PR để đánh giá.
   Nếu phát lại sai hoặc mất chốt, bỏ cờ thử, giữ bản đã lưu và xác nhận không gửi lại lượt khác cấu hình.

## Giới hạn và bằng chứng

- Chỉ ở lượt có checklist hiện hữu của #961. Giữ xử lý riêng của tham chiếu vật.
  Chỉ xét yêu cầu hành động gắn được với đúng một mục. Khi đã có câu chưa rõ, phải trích đúng câu đó.
  Khi bộ kiểm không tìm thấy hành động và không có dẫn chứng ngược, cần câu khẳng định cùng người và vật.
  Mâu thuẫn xác định và lỗi kỹ thuật vẫn chặn. Bản sửa phải qua review lại sau khi ghép.
- Lưu dấu kiểm của từng quyết định cùng nguồn dàn cảnh, nhịp nối và cấu hình trong checkpoint riêng.
  Policy v2 chỉ cho lượt bật thử. Thay đổi nguồn làm mất hiệu lực xác nhận. Không đưa quyền này vào API.
- Test test_existing_review_can_resolve_unclear_actor đỏ trên nền vì SceneCountConflict trước review.
  Chạy lại xanh cùng 25 ca khác, gồm đổi lời, sai bằng chứng, sửa một cảnh, đổi nguồn và 503.
  Cả 20 test của PR 2 đạt. Kết quả fixture chỉ kiểm tra luồng và hợp đồng bằng chứng.
- Đối chiếu lại 30 ca của scripts.outline_diagnostics và 10 bản lưu. Khi tắt, kết quả giống nền.
  Chưa đo tỷ lệ bỏ sót, chặn nhầm và xuất PDF trên lượt Gemini mới. Giữ #801 mở.

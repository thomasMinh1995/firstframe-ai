Closes #353

Đo bản chuẩn staging theo [golden dataset v1](https://github.com/thomasMinh1995/firstframe-ai/tree/dev/demo/evaluations/family-short-film-golden-v1) với một cấu hình model cố định. Báo riêng kết quả kỹ thuật, tính liền mạch và chất lượng kịch bản theo [metric v1](https://github.com/thomasMinh1995/firstframe-ai/blob/dev/docs/evaluations/screenplay-quality-rubric-v1/README.md).

- Nhánh `evaluation/benchmark-family-films-on-staging` → `dev`. Dự toán 335 dòng. Chờ #342, #344, #352.
- Kiểm `family_benchmark` · Sáu lượt sinh mới → kiểm riêng 6 PDF, liền mạch A/B 5/5 từng bước và chất lượng theo metric v1.
- SHA, RED/GREEN, bằng chứng, kiểm giao diện và tổng dòng thực tế sẽ được cập nhật trước khi mở PR.

## Tiêu chí nghiệm thu
- [ ] Kiểm checksum của bốn ca công khai và hai ca A/B do QA giữ riêng. Mỗi lượt dùng brief gốc, sinh mới Story Plan và dàn cảnh, không góp ý thủ công. Ghi riêng lượt đầu và từng lần thử lại.
- [ ] Ghi A/B đã từng được dùng để tinh chỉnh prompt, model hoặc bộ kiểm chưa. Ca đã dùng để chỉnh vẫn phải chạy hồi quy và giữ đủ mốc, nhưng không tính là kiểm cuối độc lập. Theo dõi hai ca độc lập mới tại #367. Giữ nội dung và đáp án riêng của QA ngoài Git.

### Ba kết luận cho từng ca

- [ ] **Kỹ thuật.** Yêu cầu 6/6 PDF mở được và khớp đúng bản Writer đã chọn. Ghép đúng trace, SHA, checkpoint và PDF của từng lượt. Ghi lỗi kỹ thuật, độ trễ, token và chi phí, kể cả lượt thất bại.
- [ ] **Liền mạch.** Đối chiếu từ brief qua Story Plan, dàn cảnh, Writer đến PDF. Kiểm đúng cảnh, chủ thể, thứ tự hành động, trạng thái nối và điểm dừng. A/B phải đạt tổng cộng 5/5 mốc ở từng bước dàn cảnh, Writer và PDF. Chỉ ra bước lệch đầu tiên cùng dẫn chứng, ghi rõ phần chưa xác minh.
- [ ] **Chất lượng kịch bản.** Chấm cả sáu ca theo metric v1. Dẫn khối cụ thể cho tình huống mở, diễn tiến làm thay đổi tương tác và nhịp kết. Đánh giá chuyển biến quan hệ, thoại hoặc khoảng lặng, câu kết và nhịp. Ghi thời lượng đọc diễn thử và so với mục tiêu của brief.
- [ ] Tổng hợp riêng ba kết luận, nêu tiêu chí còn trượt hoặc chưa xác minh. Không suy ra chất lượng nội dung từ số PDF hoặc số mốc đạt. Không dùng điểm nội dung để bù mốc bắt buộc bị trượt.

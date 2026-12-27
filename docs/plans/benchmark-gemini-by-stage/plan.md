# Bước 11 · Đối chứng Gemini theo công đoạn

[Phạm vi #355](https://github.com/thomasMinh1995/firstframe-ai/issues/355) theo bảng 12 bước của [#353](https://github.com/thomasMinh1995/firstframe-ai/issues/353), sau #804. Một PR tài liệu và bằng chứng trên `docs/benchmark-gemini-by-stage` → `dev`, nền `6b27c35021d42605dfe4fb358b53a668ffe63534` sau #837. Dự kiến 120–420 dòng. [Thân PR](pr-1-body.md). Giữ mở #355 đến khi đo đủ và chạy xác nhận.

## Điều kiện trước khi đo

1. Đọc lại mẫu gốc lượt 26 và các lượt 08, #827. Đối chiếu model trong cấu hình, phiên bản từ phản hồi, trace Langfuse và phiếu. Không trộn SHA vào một cặp. Kiểm sáu brief 120–180 giây theo [manifest v1.1](../../../demo/evaluations/family-short-film-golden-v1-1/README.md), giữ phiếu v1 riêng. Giữ hai ca hồi quy riêng trong vùng QA.
2. Xác nhận nghiệm thu bước 10, bốn brief 300–420 giây đã duyệt của #409, niêm phong hai ca mới theo #367 trước khi so nhóm thời lượng. Không mở hai ca đó khi đo #355. Kiểm #354 tách sinh và kiểm dàn cảnh trên cả luồng từng bước và tự động, xác minh cấu hình khi tiếp tục nháp.
3. Đo trong hạn mức Developer miễn phí, billing tắt. Xác minh SHA ảnh đang chạy, ID model, hạn mức từng phút và ngày. Không đổi backend, hạn mức hay cấu hình dùng chung. Dừng trước lô không đủ ngân sách, khi ảnh đổi hoặc mất khả năng đối soát. Chưa đủ điều kiện thì công bố phần đo được và các ô còn thiếu.
4. Lượt nghiệm thu bước 10 cần 96 lượt dự phòng cho sáu ca. Loạt đối chứng tối thiểu 10 ca × 5 bước × 2 model, chưa tính nhiều cảnh, thử lại, chuẩn bị đầu vào hay xác nhận toàn luồng. Một lần lặp thăm dò mỗi cặp. Không tính lại lỗi thành lần lặp độc lập.

## Giao thức khóa trước

- Cấu hình gốc dùng `gemini-3.5-flash-lite` toàn luồng. Ứng viên `gemini-3.8-flash`. Chỉ đổi model của một yêu cầu. Ghép theo SHA, nhóm thời lượng, ca, phiên bản, mẫu, công đoạn, cảnh, lần thử và loại thao tác. Giữ cùng mã băm input, prompt, schema, bộ kiểm, cùng provider, tham số và môi trường. Tách lời gọi lập luận và đánh giá Story Plan khỏi lời gọi lập kế hoạch. Không ghép kết quả cuối của các lượt tự sinh khác nhau.
- Giữ giới hạn 180 giây và 4.096 token đầu ra mỗi yêu cầu như cấu hình, 16 lượt và 65.536 token đầu ra tối đa mỗi nháp. Giữ nguyên ngân sách thời gian riêng của Critic. Không tự đặt lại hạn khi sửa nội dung. Lưu yêu cầu đầu, thử lại, lỗi dịch vụ và lần tự sửa riêng. Khi trạng thái gửi không rõ, đối chiếu theo ID trước khi làm tiếp.
- Phiếu v1 và [v1.1](../../evaluations/screenplay-quality-rubric-v1-1/README.md) chấm cùng đầu ra của sáu ca gốc. Chỉ v1.1 cho bốn ca dài. Tách nhóm và các biến thể khác cốt truyện. Đếm riêng chưa chạy, chưa xác minh, lỗi kỹ thuật, bỏ lọt và chặn nhầm. Chỉ dùng nhãn từ dẫn chứng đã đọc. Không chấm bản thô bị từ chối như kịch bản đã duyệt.
- Giữ cấu hình gốc nếu thiếu cặp hợp lệ, chưa rõ lợi ích hay có hồi quy ở mốc bắt buộc. Ưu tiên đúng điểm dừng, người, thứ tự, trạng thái nối rồi mới xét chất lượng kể chuyện, tỉ lệ hoàn tất, độ trễ và chi phí. Lỗi kỹ thuật không được coi là chất lượng thấp. Không đổi mặc định theo một mẫu thăm dò.
- Trước #366 phải khóa cấu hình ứng viên, đối chiếu đầy đủ từ brief đến PDF với trace, kiểm tiếp tục nháp và quay về cấu hình một model trên dự án mới. Không phối hợp model, mở mẫu kín hay triển khai vLLM trong PR này.

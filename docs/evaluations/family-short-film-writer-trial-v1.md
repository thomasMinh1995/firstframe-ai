# Thử Writer nới thoại trước điểm cắt

Ứng viên runtime `e217039b1835bfda4e5a5a2c2054b443d66cbfe4`. Đối chiếu [bản chuẩn](family-short-film-dev-baseline-v1.md) bằng [metric v1](screenplay-quality-rubric-v1/README.md). Từng cặp dùng cùng proposal đầu vào, bản dàn cảnh QA duyệt, ngữ cảnh cảnh trước, Ollama qwen2.5:7b và cấu hình của lượt nền. Lượt A/B lưu câu trả lời, mã ẩn phiên bản và lỗi trước khi gọi model. Đổi thứ tự A/B giữa các ca. Phiếu của hai người đọc độc lập vẫn đang chờ.

## Điểm cắt và mạch kể

| Ca | Mốc Writer trước → thử | Chi tiết trong bản thử |
| --- | --- | --- |
| Chiếc khóa kéo | **2/2 → 2/2** điểm cắt. **12/12** mốc thứ tự và trạng thái đạo cụ. | Ba vẫn gỡ vải rồi chà nến rồi hai người kéo thử. Bốn câu trước câu khóa có ba lần ba đề nghị giúp. Mai chỉ gọi “Ba…”. Khoảnh khắc Mai chủ động góp tay vẫn nằm ở động tác giữ nắp đã có từ bản nền. |
| Chiếc cúc áo | **2/2 → 2/2** điểm cắt. **11/11** mốc thứ tự và trạng thái đạo cụ. | Áo đã khâu ở trên bàn trước câu hỏi của bà Lan. Huy đáp “Mẹ, con thấy rồi” và “Được, mẹ làm đi”. Các câu chủ yếu xác nhận chuyện cúc lỏng và các công đoạn khâu. Huy giúp mẹ ở khối giữ vạt như bản nền. |
| Bát canh để phần | **0/2 → 2/2** điểm cắt trong Writer. | Cảnh một mình Vy dừng khi đặt lồng bàn. Cảnh hai dừng ngay khi Vy buông bát. Vy nói “Cảm ơn mẹ” trước mốc. Cử chỉ chia canh đã thể hiện việc đáp lại, hai tiếng gọi ngập ngừng ở đầu cảnh đóng góp ít. |
| Chậu húng qua ngưỡng cửa | **1/2 → 2/2** điểm cắt trong Writer. | Hà nói “Bố giữ vững, con nhấc” rồi hai người đưa chậu vào hiên và buông tay. Phần thân đã có việc phối hợp cụ thể. Ông Bình nói “Được, con” trước cả đề nghị đầu tiên của Hà, nên lượt đáp còn thiếu tự nhiên. |

Điểm mở–thân–kết của *Bát canh* và *Chậu húng* rõ hơn nhờ khôi phục đúng hai cảnh. Câu kết của hai ca hồi quy vẫn có nhịp chuẩn bị qua hành động. Thoại thêm chưa cho thấy chuyển biến quan hệ rõ hơn ở hai ca này.

## Thời lượng và kiểm cuối

| Ca | Lời đọc bằng giọng Linh 190 từ/phút | Ước lượng toàn cảnh nếu giữ cùng nhịp thao tác |
| --- | --- | --- |
| Chiếc khóa kéo | 1,27 → 6,53 giây | **1:48–2:43** |
| Chiếc cúc áo | 2,07 → 12,30 giây | **1:54–2:47** |

Khoảng trên cộng chênh lệch tiếng nói đo được vào khoảng hành động của bản chuẩn. Chưa có buổi diễn thử các động tác và khoảng lặng. Hai ca vẫn có khả năng dưới 2 phút khi diễn nhanh.

Ca kiểm cuối A chạm `ScreenplayContextTooLarge` ở cảnh ba trên cả hai bản. Hai cảnh đầu có đầu ra và cảnh cuối ở trạng thái **chưa xác minh**. Ca kiểm cuối B có bản Writer đầy đủ ở cả hai lượt. Brief, bản trung gian và phiếu chi tiết được giữ ở hồ sơ QA riêng.

## Quyết định

Ứng viên giữ được hành động và điểm cắt trên hai ca hồi quy, đồng thời khôi phục phần kết ở hai ca phát triển. Mức cải thiện phần thân ở hai ca hồi quy vẫn chưa đạt tiêu chí chọn, và mốc cuối của ca A còn thiếu bằng chứng. Ứng viên nằm ở PR draft. Hai lượt brief đến PDF có ảnh trên dev thuộc bước sau khi chọn ứng viên đủ điều kiện.

Langfuse trong phép đo xác minh Story Plan của các lượt bản chuẩn công khai. Phép so Writer sử dụng proposal, snapshot và Dataset với bản dàn cảnh đóng băng, theo [hồ sơ bằng chứng](../testing/golden-run-evidence.md).

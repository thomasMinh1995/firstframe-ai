# Bản chuẩn FirstFrame phim ngắn gia đình v1

Mục tiêu phim ngắn 2–3 phút với một việc thường ngày làm hiện rõ quan hệ gia đình. Dùng [metric v1](screenplay-quality-rubric-v1/README.md) và [bộ ca v1](../../demo/evaluations/family-short-film-golden-v1/manifest.json). Chấm mốc cắt từng cảnh trước, sau đó mới đọc chất lượng và ước lượng thời gian diễn.

## Cấu hình và nguồn

- Hai ca cũ dùng hồ sơ đã chạy với Story Plan và dàn cảnh ở `5728f17`, Writer và PDF ở `03c2eb6`. Brief khớp từng trường với bản golden. So trực tiếp cây `backend/app` và `domains` cho thấy mã tương ứng ở `dev` vẫn giữ nguyên. [PR Writer](https://github.com/thomasMinh1995/firstframe-ai/pull/300)
- Hai ca phát triển mới chạy qua API FirstFrame tại `47c38ce`. `356b01d` trên dev thêm tiện ích hồ sơ và tài liệu. SQLite và thư mục Dataset tạo riêng theo lượt. Ollama `qwen2.5:7b`, digest `845dbda0ea48`, context 16384, temperature 0.3 và timeout 180 giây.
- Dàn cảnh trước duyệt ghi kết quả AI. Dàn cảnh QA duyệt bằng các mốc trong bộ ca và là nguồn đóng băng của Writer. Hai vai trò này được giữ ở các snapshot riêng. PDF kiểm byte, selection, nội dung đúng thứ tự và ảnh được chọn nếu có.
- Điểm nội dung do Codex đọc theo phiếu v1. Thời lượng là ước lượng nhịp diễn và thao tác. Hai ca cũ có thời gian đọc câu cuối bằng giọng Linh. Chưa có phiếu đọc độc lập hoặc buổi diễn thử với diễn viên.

## Điểm dừng và bước lệch đầu tiên

| Ca | Cảnh 1 trong Writer | Cảnh 2 trong Writer | Bước lệch đầu tiên và cách sửa trong lượt |
| --- | --- | --- | --- |
| Chiếc khóa kéo | **Đạt**. Khối 6 kết khi Mai ngừng tay, va-li vẫn trong nhà và vải mắc sau lần kéo thứ hai. | **Đạt**. Gỡ vải, chà nến, giữ nắp và kéo thử nối nhau ở khối 2–4. Khối 7 đúng người, đúng câu hỏi và đúng chỗ cắt. Tổng **12/12** mốc bắt buộc. | Story Plan ghi kéo va-li và cho khóa chạy trước lúc kéo thử. QA sửa diễn tiến ở dàn cảnh duyệt. Bản Writer và PDF giữ thứ tự đã sửa. |
| Chiếc cúc áo | **Đạt**. Khối 5 Huy thả tay, áo vẫn trên bàn, mẹ chưa vào. | **Đạt**. Khối 2–5 xỏ chỉ, giữ vạt, khâu rồi đặt áo. Khối 7 là câu hỏi nguyên văn của bà Lan. Tổng **11/11** mốc bắt buộc. | Story Plan thêm nhịp Huy nhìn áo sau câu cắt. Dàn cảnh đề xuất còn đưa bà Lan vào cảnh một và thiếu câu khóa ở cảnh hai. QA sửa ở bản duyệt. Writer và PDF cắt tại câu hỏi. |
| Bát canh để phần | **Trượt**. Khối 1 có mốc đặt lồng bàn. Khối 2 đưa bà Thu và bát canh vào; khối 3 lặp phần chia canh của cảnh hai. | **Trượt**. Vy buông tay tại khối 3. Khối 4 vẫn để Vy nói. | Story Plan thiếu nhịp đặt lồng bàn ở điểm nối. Dàn cảnh đề xuất còn thêm thổi canh sau mốc. Bản dàn cảnh QA đã sửa cả hai điểm cắt. Writer lại làm lệch cả hai, và PDF giữ bản Writer đó. |
| Chậu húng qua ngưỡng cửa | **Đạt**. Khối duy nhất kết khi Hà còn giữ chậu ở phía sân. | **Trượt**. Mở bằng Hà lên tiếng trước lúc ông Bình bước đến. Bản dừng ở lời hứa giúp, chưa đưa chậu vào hiên và buông tay. | Ending của Story Plan thêm nhịp đứng sau khi buông tay. Dàn cảnh đề xuất còn thiếu mốc Hà đưa chậu trở về phía sân ở cảnh một. QA chốt lại trong bản duyệt. Writer cảnh hai thiếu phần phối hợp và phần kết. |

Hai ca hồi quy qua đủ mốc ở Writer và PDF sau bước duyệt. Ở cả hai, luồng tự sinh sớm hơn có lệch. *Bát canh để phần* cho thấy PDF khớp bản nguồn. Bản nguồn trượt mốc.

## Chất lượng kể chuyện ở bản Writer

| Ca | Mở–thân–kết | Chuyển biến quan hệ | Lời thoại và khoảng lặng | Câu kết và nhịp | Ước lượng |
| --- | --- | --- | --- | --- | --- |
| Chiếc khóa kéo | **Rõ**. Lần kéo thứ hai thất bại dẫn tới nhịp ba ngồi xuống sửa. | **Có dấu hiệu**. Mai giữ nắp ở cảnh 2 khối 4, cho thấy phối hợp. Cử chỉ xung quanh nhịp này chủ yếu là mô tả tư thế. | **Có dấu hiệu**. Câu hỏi hợp vai. Khoảng lặng đổi rất ít từ lúc gỡ vải sang lúc chà nến. | **Rõ**. Ba đặt nến, nhìn Mai rồi mới hỏi giờ đi. | **1:43–2:38**. Có thể đạt với nhịp vừa; diễn nhanh có thể hụt. |
| Chiếc cúc áo | **Rõ**. Cúc lỏng làm Huy phải mở lại nếp gấp, sau đó bà Lan ngồi cùng Huy để sửa. | **Có dấu hiệu**. Huy dịch áo và giữ vạt. Có thể diễn thêm dấu hiệu Huy nhận ra mẹ cần mình giúp. | **Có dấu hiệu**. Câu cuối hợp vai, phần khoảng lặng ở thân thiên về cử chỉ chung. | **Rõ**. Bà Lan lay cúc, đặt áo đã sửa lên bàn rồi hỏi. | **1:44–2:37**. Có thể đạt với nhịp vừa; diễn nhanh có thể hụt. |
| Bát canh để phần | **Có dấu hiệu**. Cảnh một đã kể xong việc chia canh. Cảnh hai lại kể cùng thao tác. | **Có dấu hiệu**. Bà Thu đẩy một bát và Vy chia làm hai. | **Chưa rõ**. Cảnh một dùng lời thoại để đọc hành động của bà Thu. Cảnh hai có lời Vy nhắc lại việc vừa làm. | **Chưa rõ**. Câu giải thích sau khi Vy đã buông tay làm loãng nhịp cắt. | **Dưới 2 phút** theo ước lượng thao tác nâng lồng bàn, dịch và chia bát, có phần lặp. Tính thời lượng lại sau khi có bản qua mốc. |
| Chậu húng qua ngưỡng cửa | **Chưa rõ**. Kịch bản có trở ngại rồi dừng khi bố mới tới giúp. | **Có dấu hiệu**. Bố chủ động lại gần Hà. Hai người chưa thực sự phối hợp. | **Có dấu hiệu**. Hà gọi bố đúng vai. Lời bố được kể trong khối hành động và chưa có lượt thống nhất. | **Chưa rõ**. Sự kiện đặt chậu vững và buông tay không xuất hiện. | **Dưới 2 phút**. Bản lưu mới có một lần thử kéo, một lượt gọi bố và một nhịp bố đến gần. |

## Truy bằng chứng

| Ca | Langfuse Story Plan | PDF đã đọc và đối chiếu |
| --- | --- | --- |
| Chiếc khóa kéo | `043a4208e2154499989ed0e807f79ae5`, 13 observation, critic lỗi | 2 trang, 2 ảnh, 15 mục theo đúng thứ tự Writer |
| Chiếc cúc áo | `d1fcf57ba69049eeacf51f28d960eea5`, 8 observation, critic hoàn tất | 2 trang, 2 ảnh, 14 mục theo đúng thứ tự Writer |
| Bát canh để phần | `fe52a5d2757f49d58c61d350c4121127`, 13 observation, có checkpoint trước lỗi critic | 1 trang chữ, 9 mục theo đúng thứ tự Writer |
| Chậu húng qua ngưỡng cửa | `0115356a3a2c466eb9ba5d72335585d6`, 13 observation, có checkpoint trước lỗi critic | 1 trang chữ, 5 mục theo đúng thứ tự Writer |

Lượt Writer, dàn cảnh, bản xuất đọc từ snapshot và Dataset theo project. Langfuse thực tế xác minh tại Story Plan. Mỗi lần chọn PDF giữ ID selection và SHA-256 riêng, kiểm theo bản Writer đã đọc.

## Phép thử Writer tiếp theo

Giữ bản dàn cảnh QA và ngữ cảnh cảnh trước làm đầu vào chung. Hai ca cũ cần thấy Mai và Huy chủ động phối hợp hơn trước câu khóa. Ca *Bát canh để phần* cần bảo toàn điểm cắt khi khóa bằng động tác, nhất là khi mốc ghép cùng câu quy định số người và khi cảnh cuối dùng động tác buông tay. Ở *Chậu húng qua ngưỡng cửa*, cần hiện lời thống nhất cách nhấc trước hành động đưa chậu vào hiên và cắt khi hai người buông tay. Đọc nội dung mới và mốc theo cùng phiếu v1. Hai ca kiểm cuối và phiếu chi tiết được cất riêng đến khi khóa ứng viên.

## Hai ca kiểm cuối

Hai ca dùng brief đã khóa checksum và hồ sơ QA hạn chế quyền truy cập. Ghi cả lượt lỗi kỹ thuật, bản dở dang và trường hợp chưa có PDF. Tác vụ lập báo cáo công khai chỉ đọc trạng thái kỹ thuật, như mã lỗi giới hạn ngữ cảnh trước khi sinh cảnh. Phiếu và đầu ra kiểm cuối nằm trong hồ sơ riêng để đối chiếu sau khi đóng băng Writer thử. Không gắn raw brief hoặc kết quả chi tiết vào PR.

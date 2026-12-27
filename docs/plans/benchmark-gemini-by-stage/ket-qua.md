# Đối chứng theo công đoạn · 27/12/2026

**Giữ Flash-Lite làm đối chứng. Chưa chọn model thắng.** Đã xác minh 121 yêu cầu lịch sử, gồm 117 phản hồi thành công cùng một model và 4 lỗi HTTP 503. Chưa có cặp sinh mới Flash và Flash-Lite trên cùng đầu vào. Không dùng chênh lệch giữa các phiên bản để xếp hạng model.

[Điều kiện và cách đo](plan.md) · [Kiểm tra ngoại tuyến](kiem-tra.md) · [Bản đo #355](https://github.com/thomasMinh1995/firstframe-ai/issues/355) · [Nền sau #837](https://github.com/thomasMinh1995/firstframe-ai/commit/6b27c35021d42605dfe4fb358b53a668ffe63534)

## Điều kiện chạy

| Điều kiện | Bằng chứng | Quyết định |
|---|---|---|
| #405 và #310 | Manifest v1.1 khớp `84268e80b85af58f8f19c01e49eccd92af2e5a459b4e015c34d35505224fe96c`. Đọc đủ 4 + 2 brief, 13 cảnh, 58 mốc. | Có thể phát lại sáu ca hồi quy. |
| #804 và #353 | #837 đã squash. Chưa có lô sáu nháp mới sau bước 10. | Cần đo riêng trên một SHA đã xác nhận. Không điền điểm cũ vào lô này. |
| #409 | Chưa xác minh được bốn brief 5–7 phút có ID, checksum, quyền mở rộng và kết luận thời lượng. | Chuẩn bị hai bản mở rộng và hai chuyện mới, duyệt thay đổi trước khi đo. |
| #367 | Chưa xác minh niêm phong hai mẫu mới. Hai ca riêng trong bộ sáu chỉ là hồi quy. | Kiểm biên nhận và checksum trước khi so thời lượng, giữ kín nội dung đến khi khóa ứng viên. |
| #354 | Chưa xác minh chọn riêng năm công đoạn. Cấu hình nháp hiện có bốn vị trí provider. Sinh và kiểm dàn cảnh dùng chung một vị trí. | Chưa chấp nhận chuyển model giữa hai bước qua cấu hình sản phẩm. |
| Dịch vụ | Kiểm hai ID bằng GET metadata với xác thực Developer của Staging, đều HTTP 200, hỗ trợ `generateContent`. Billing tắt. | Quyền đọc metadata chưa xác nhận sinh thành công. Không sử dụng Vertex hoặc model thay thế. |

### Ngân sách

Ảnh chụp lúc 02:24:25 UTC 27/12, cửa sổ từ 08:00 UTC 26/12. Chỉ số dùng chung có độ trễ và không giữ chỗ cho QA.

| Model | Lượt/phút | Trần ngày | Lượt ghi nhận | Khả năng chạy |
|---|---:|---:|---:|---|
| `gemini-3.5-flash-lite` | 15 | 500 | 487 | Còn tối đa 13, thiếu ít nhất 83 cho lô dự phòng 96. |
| `gemini-3.8-flash` | 5 | 20 | Không thấy chuỗi sử dụng riêng | Tối đa 20 mỗi ngày, chưa xác minh bằng lần sinh. |

Cần tối thiểu 50 lượt mỗi model cho một mẫu ở mỗi ô, tức 30 cặp ngắn và 20 cặp dài. Riêng Flash cần ít nhất ba cửa sổ ngày nếu dùng toàn bộ hạn mức cho thử nghiệm. Khi đo tất cả cảnh Writer và Critic, số lượt thực tế sẽ cao hơn. Dự trù riêng lô xác nhận đầu cuối. Không tăng quota hoặc tính lượt lỗi thành mẫu bổ sung.

Ước lượng trước khi gửi, dựa trên tổng mức cao nhất từng bước của Flash-Lite trong ba đợt. Với 10 bộ năm bước cho mỗi bên, lấy mốc tham khảo khoảng 319.600 token vào và 531 giây chờ cộng dồn cho cả hai bên. Đây là ngoại suy từ truyện ngắn và độ trễ Lite, chưa tính cảnh bổ sung, thời gian điều tiết hay thử lại. Nếu mỗi yêu cầu dự trù 4.096 token đầu ra, 100 yêu cầu có trần 409.600. Ngân sách trả phí được phép là 0 USD. Chưa có số đo giá thành thực tế theo hóa đơn.

## Số liệu lịch sử của Flash-Lite

Một lượt mỗi ca trong từng đợt. Mỗi đợt sáu brief 2–3 phút, cùng bộ gốc nhưng khác SHA và chính sách. Đọc lại đủ 18 phiếu v1 và 12 phiếu v1.1 có sẵn. Phiếu v1.1 của lượt 26 không có trong hồ sơ đã đối chiếu. Tổng thời gian là tổng thời gian chờ từng yêu cầu, gồm lỗi, không phải thời lượng phim. Chỉ cộng token Google trả về.

|Đợt, policy|SHA|Kỹ thuật|Liền mạch v1|Liền mạch v1.1|Trace|Token vào / ra|Tổng giây|
|---|---|---|---|---|---|---|---|
|26 · 2| `e4da84b84`|3/6|1/6|Thiếu phiếu|43/43|125795 / 19605|118.524|
|08 · 8| `5b136d91c`|1/6|0/6|1/6|37/37|126839 / 18500|81.282|
|827 · 10| `7de7aa017`|2/6|1/6|1/6|41/41|130392 / 18093|108.672|

### Theo lần gửi

Đối chiếu từng lần theo ID quy trình, SHA, bước, ba mã băm của yêu cầu, phản hồi thô, đầu ra đã phân tích và số token. 117/117 phản hồi HTTP 200 khớp model yêu cầu, phiên bản trả về và sự kiện Langfuse. Bốn lần HTTP 503 khớp trạng thái lỗi, không có phiên bản phản hồi để xác minh. Không có sự kiện sinh thừa trong phạm vi 18 trace đã lưu. Trung vị tính theo các phản hồi HTTP 200. Hai dòng cuối chỉ dùng để đối soát tổng.

|Công đoạn|Lượt gửi|HTTP 200|503|Token vào|Token đầu ra|Trung vị khi 200 (s)|Flash|
|---|---|---|---|---|---|---|---|
|Story Plan|19|18|1|118897|12458|3.035|Chưa đo|
|Sinh dàn cảnh|33|31|2|121730|19066|2.321|Chưa đo|
|Kiểm dàn cảnh|7|7|0|7098|137|0.948|Chưa đo|
|Writer|13|13|0|21285|2826|1.585|Chưa đo|
|Critic|12|12|0|8793|2809|1.296|Chưa đo|
|Phân tích brief|18|18|0|31878|2719|1.446|Ngoài cặp|
|Đánh giá Story Plan|19|18|1|73345|16183|2.965|Ngoài cặp|

### Theo ca và lần lặp

Ô P (Story Plan), S (sinh dàn cảnh), K (kiểm dàn cảnh), W (Writer), C (Critic) ghi số lần HTTP 200 trên tổng lần gửi. Dấu — nghĩa là không có lần gửi ở bước đó. Đ, T và ? lần lượt là đạt, trượt và chưa xác minh về nội dung. Đề xuất là bản dùng chấm v1, khác bản thô hoặc bản bị chặn. Tất cả dòng dưới đây mới có phía Lite. Chỉ báo hai ca riêng trong tổng sáu ca.

|Đợt|Mẫu 2–3 phút · lần 1|P|S|K|W|C|Bản thô 1 → đề xuất|Bước đầu lệch v1 hoặc nơi bị chặn|
|---|---|---|---|---|---|---|---|---|
|26|Chiếc khóa kéo|1/2|1/1|1/1|2/2|2/2|T → Đ|Trọn luồng đạt v1|
|26|Chiếc cúc áo|1/1|1/1|1/1|2/2|2/2|T → T|Story Plan · 2/action-2|
|26|Bát canh để phần|1/1|1/1|1/1|2/2|2/2|T → T|Dàn cảnh · 2/action-3|
|26|Chậu húng qua ngưỡng cửa|1/1|2/2|—|—|—|T → ?|Bị chặn ở dàn cảnh|
|08|Chiếc khóa kéo|1/1|2/2|1/1|1/1|—|T → ?|Bị chặn ở Writer|
|08|Chiếc cúc áo|1/1|1/1|1/1|2/2|2/2|T → T|Story Plan · 2/action-2|
|08|Bát canh để phần|1/1|2/2|—|—|—|T → ?|Bị chặn ở dàn cảnh|
|08|Chậu húng qua ngưỡng cửa|1/1|2/2|—|—|—|T → ?|Bị chặn ở dàn cảnh|
|827|Chiếc khóa kéo|1/1|2/2|1/1|2/2|2/2|T → Đ|Trọn luồng đạt v1|
|827|Chiếc cúc áo|1/1|1/3|1/1|2/2|2/2|T → T|Story Plan · 2/action-2|
|827|Bát canh để phần|1/1|2/2|—|—|—|T → ?|Bị chặn ở dàn cảnh|
|827|Chậu húng qua ngưỡng cửa|1/1|2/2|—|—|—|? → ?|Bị chặn ở dàn cảnh|

### Trước và sau kiểm theo v1

Mỗi ô là số ca **đạt / trượt / chưa xác minh**. Phiếu phụ cho dàn cảnh thô lần một giúp xác định bước lệch. Không suy ra bộ lọc đã sửa đúng chỉ từ thay đổi giữa hai cột, vì có thể có lần sinh sửa ở giữa.

|Đợt|Story Plan|Dàn cảnh thô 1|Dàn cảnh đề xuất|Writer|PDF|
|---|---|---|---|---|---|
|26|5/1/0|0/6/0|1/2/3|1/2/3|1/2/3|
|08|5/1/0|1/5/0|0/1/5|0/1/5|0/1/5|
|827|5/1/0|1/4/1|1/1/4|1/1/4|1/1/4|

- **Chiếc khóa kéo**. Ở #827, dàn cảnh thô lần một trượt điểm dừng cảnh hai. Đề xuất và hai mốc cắt trên PDF đạt. Lời nhận xét sau động tác gỡ vải vẫn cần đọc lại.
- **Chiếc cúc áo**. v1 trượt từ Story Plan ở cả ba đợt. v1.1 cho phép Huy không giữ vạt nên lượt 08 đạt. Ở #827, v1.1 vẫn trượt từ dàn cảnh do đổi chỗ cúc.
- **Bát canh để phần**. Đợt 08 sau sửa vẫn thiếu bằng chứng hai bát và chuyển chỗ đặt bát ở nhịp cuối. Ở #827, đẩy về phía mẹ chưa chứng minh đã đặt trước mặt mẹ.
- **Chậu húng qua ngưỡng cửa**. Đợt 08 bản thô đầu thiếu động tác đặt. Phiếu bổ sung lần hai đạt nhưng hệ thống vẫn chặn, cần rà lại #725. Ở #827, cả hai phiếu chưa xác minh được điểm dừng cảnh hai.

### Writer và Critic trên hồ sơ gốc

| Đợt | Cảnh Writer có đầu ra | Câu đề xuất tự do | Khớp sau lọc | Câu kết khóa | Lần kiểm Critic | Khối được kiểm | Góp ý lưu có dẫn chứng |
|---|---:|---:|---:|---:|---:|---:|---:|
| 26 | 6 | 15 | 8 | 2 | 6 | 55 | 1 |
| 08 | 3 | 4 | 2 | 1 | 2 | 14 | 0 |
| #827 | 4 | 9 | 6 | 2 | 4 | 35 | 1 |

Có 16/28 câu tự do trùng cả người nói lẫn chữ trong cùng cảnh sau lọc. Đếm theo số lần xuất hiện, chuẩn hóa Unicode và khoảng trắng, loại câu kết đã khóa ở cả hai phía. Chừng đó chưa chứng minh lời đến đúng nhịp hoặc 12 câu còn lại nên được giữ. Số góp ý là số mục đã lưu có trường dẫn chứng, chưa xác nhận từng góp ý đúng nghĩa. Không suy chất lượng từ số câu hay số góp ý.

## Khả năng tái sử dụng trên nền #837

Tái tạo riêng từng bước bằng nguồn đóng băng. Nếu đổi bước hoặc sai mã băm thì dừng nhánh phát lại đó. Chỉ đưa lại đầu ra cũ sau khi khớp cả ba mã băm. So sánh cấu trúc thân yêu cầu do hai adapter dựng cục bộ, không gửi mạng. Mỗi ô là số khớp trên số yêu cầu dựng được ở bước đó. Các bước được dựng độc lập nên một bước sau có thể có mẫu ngay cả khi bước trước chưa phát lại được.

|Lần 1 · nhóm 2–3 phút|P|S|K|W|C|Tổng khớp|
|---|---|---|---|---|---|---|
|26|0/6|5/9|0/2|0/5|6/6|11/28|
|08|6/6|10/11|2/2|3/3|2/2|23/24|
|827|6/6|6/11|0/1|2/2|4/4|18/24|

- Có 52/76 yêu cầu trùng công đoạn, input, prompt và schema với lịch sử. 24 yêu cầu khác điều kiện, gồm 3 chỗ lệch thứ tự bước. Không dùng lại đầu ra bị lệch. Lời gọi đánh giá Story Plan là bước phụ, 12/12 yêu cầu dựng được khớp. Mọi lần phát lại dùng chính sách 13, khác chính sách cũ, nên không tính các số này thành cặp model.
- Năm cảnh Writer có yêu cầu khớp đều giữ nguyên thứ tự, người nói và chữ sau lọc. Ba cảnh khác bị chặn trước khi tạo yêu cầu và năm yêu cầu khác đầu vào hoặc prompt. Không ước lượng hiệu quả Writer cho tám cảnh đó.
- Phát lại riêng bộ kiểm dàn cảnh #704 đạt 12/12 mẫu hợp lệ và 32/32 mẫu sai. Trên 13 cảnh cuối #813 còn chặn nhầm 2/9 và lọt 1/4. Trên 13 cảnh cuối #827 chặn nhầm 1/8, lọt 0/3 và 2 chưa xác minh. Kết quả cùng văn bản không đổi so với #834. Đây là kiểm thuật toán, không phải chất lượng model mới.

## Quyết định cho từng công đoạn

| Bước | Cần đo khi đủ điều kiện | Ứng viên hiện tại |
|---|---|---|
| P | Yêu cầu tác giả có căn cứ qua từng phần, so đề xuất gốc với bản áp dụng | Giữ Lite |
| S | Người, vật, trạng thái và thứ tự đến đúng điểm dừng trước và sau một lần sửa | Giữ Lite |
| K | Tách sai bị bỏ lọt, đúng bị chặn và chưa rõ, kiểm lại trích dẫn theo cảnh | Giữ Lite |
| W | So khối trước và sau lọc, thoại trước thao tác, diễn tiến, ước tính và đọc diễn | Giữ Lite |
| C | Góp ý có đúng khối và không thay chủ đích, phân biệt góp ý thô với phần được duyệt | Giữ Lite |

Cả năm quyết định đều tạm thời. Chưa có cặp thật, còn thiếu 30/30 cặp ở nhóm ngắn và 20/20 ở nhóm dài trong thiết kế tối thiểu. Chưa đo tác động model ở bất kỳ bước nào, chưa chạy cấu hình phối hợp. Để quay về đối chứng, giữ Developer và một model Lite cho mọi bước, không trộn checkpoint với cấu hình thử, xác minh trace ở dự án mới. Chỉ xem xét #366 sau khi khóa và xác nhận ứng viên theo [kế hoạch](plan.md).

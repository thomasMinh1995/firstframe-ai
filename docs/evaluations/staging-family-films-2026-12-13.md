# Sáu phim gia đình trên staging · Metric v1

Ngày 13/12/2026 · [#353](https://github.com/thomasMinh1995/firstframe-ai/issues/353) · [Deploy a9b0148](https://github.com/thomasMinh1995/firstframe-ai/actions/runs/49069151327/job/150938723207) · [Chạy qua giao diện ở #352](../testing/staging-352-brief-to-pdf.md)

**Chưa đạt nghiệm thu.** Sáu lượt chuẩn có một PDF khớp bản chọn. B giữ đúng cả hai điểm dừng nhưng sai thứ tự và hướng của hành động từ dàn cảnh. Năm lượt còn lại gián đoạn trước khi xuất. Ở [các lần bổ sung](#thử-lại-sau-gián-đoạn), Writer cảnh 2 của *Bát canh để phần* trả HTTP 200. A dừng trước Writer dù tất cả yêu cầu đều thành công. Giữ nguyên kết quả từng lượt.

[GIF sáu trace](assets/staging-353/steps.gif) · [Writer mới lưu một cảnh](assets/staging-353/partial-writer.jpg) · [PDF sau lỗi góp ý](assets/staging-353/pdf.jpg)

## Cách kiểm

1. Đối chiếu SHA `a9b0148e5b3e50bae71145ae366fbd8da5283960` của hai image từ `dev`, HTTPS, tình trạng Gemini không gắn billing và kết nối Langfuse. Giữ AI của dịch vụ web ở trạng thái tắt. Lượt Google Login trên `dcce5bc` đã được ghi ở #352 và nằm ngoài sáu ca.
2. Kiểm SHA-256 của hai tệp so với [manifest v1](../../demo/evaluations/family-short-film-golden-v1/manifest.json). Cả hai khớp. Dùng đúng tiêu đề, ý tưởng, ràng buộc và ngôn ngữ. A/B đã được dùng khi kiểm và chỉnh khâu dàn cảnh ở #350–#351. Chỉ coi là hồi quy. [#367](https://github.com/thomasMinh1995/firstframe-ai/issues/367) theo dõi hai ca kiểm độc lập mới.
3. Trong container backend của bản đã triển khai, chạy tuần tự với dự án và SQLite tạm riêng từng lượt. Dùng luồng tự động của ứng dụng, nhận bản, chọn và xuất qua các hàm API. Sinh mới đến nơi luồng dừng. Không nạp lại Story Plan, dàn cảnh, đáp án hoặc phản hồi cũ. Không góp ý thủ công. Giữ các lần tự sửa của ứng dụng.
4. Cố định `gemini-3.5-flash-lite`, timeout 180 giây, tối đa 24 yêu cầu mỗi lượt, tối đa 4.096 token đầu ra mỗi yêu cầu. Giãn cách tối thiểu 4,5 giây giữa hai lần gửi trong cùng lượt. Chỉ tiến trình QA nhận khóa. Dừng gửi sau phản hồi lỗi.
5. Đọc trace thuộc đúng project, môi trường, release và lượt. Kiểm mã băm đầu vào, prompt, schema, đầu ra có dữ liệu, các bản dàn cảnh thô, sửa và áp dụng. Ghép từng cảnh đã lưu, bản nhận, lựa chọn và tệp PDF theo [quy trình bằng chứng](../testing/golden-run-evidence.md). Mở từng trang PDF đã kết xuất, kiểm thứ tự, dấu, người nói và nội dung theo bản chọn.
6. Chạy [phiếu chấm v1](../testing/metric-v1.md) cùng [quy tắc đọc](screenplay-quality-rubric-v1/README.md). Một lượt đọc bằng Codex, chưa có người đọc độc lập. Ước tính thời lượng diễn theo nhịp. Giữ bản thô, mã định danh, phiếu có trích dẫn và đáp án QA ngoài Git.

## 1. Kỹ thuật · Lượt đầu

| Ca | Kết quả | Sự kiện gặp HTTP 503 | Yêu cầu | Quan sát | Giây tạo nháp | Token vào / ra | USD tham khảo |
| --- | --- | --- | ---: | ---: | ---: | ---: | ---: |
| Chiếc khóa kéo | Chưa có PDF | Kiểm dàn cảnh, lần gửi 5 | 5 | 11 | 18,81 | 14.243 / 2.641 | 0,0108754 |
| Chiếc cúc áo | Chưa có PDF | Làm rõ brief, lần 1 | 1 | 4 | 0,60 | — | — |
| Bát canh để phần | Chưa có PDF | Sửa dàn cảnh 1, lần 5 | 5 | 10 | 18,84 | 13.691 / 2.369 | 0,0100298 |
| Chậu húng qua ngưỡng cửa | Writer có 1/2 cảnh | Viết cảnh 2, lần 8 | 8 | 20 | 32,35 | 16.045 / 2.503 | 0,0110710 |
| Hồi quy A | Chưa có PDF | Sinh dàn cảnh, lần 4 | 4 | 8 | 14,19 | 10.718 / 1.682 | 0,0074204 |
| Hồi quy B | PDF 1 trang, đủ 13 khối | Góp ý sau Writer, lần 11 | 11 | 31 | 45,58 | 19.901 / 2.838 | 0,0130653 |

- Có 5/6 Story Plan, 4/6 dàn cảnh thô, 2/6 dàn cảnh được áp dụng, 1/6 Writer hoàn chỉnh và 1/6 PDF. Không có lỗi liên kết chứng cứ ở các bước đã hoàn tất. Hai ca đến Writer đều có kiểm điểm cắt và áp dụng dàn cảnh trước khi viết.
- Langfuse có 84 quan sát thuộc 6 trace. Khớp 34/34 yêu cầu, 28/28 phản hồi có dữ liệu, 28/28 bản ghi token và 10/10 bản dàn cảnh ở các mốc đã ghi. Sáu yêu cầu trả 503. B đã có bản lưu khi Critic lỗi nên vẫn xuất được. *Chiếc khóa kéo* và *Chậu húng qua ngưỡng cửa* còn có cảnh báo kiểm dẫn chứng ở phần góp ý Story Plan.
- Tổng 74.598 token vào và 12.033 token ra. Langfuse ước tính 0,0524619 USD trên phần có dữ liệu. Đây là giá tham khảo. Dự án Gemini không gắn billing. Không quy token hay chi phí bằng 0 cho các yêu cầu thiếu dữ liệu. Giây tạo nháp tính đến khi dừng hoặc sẵn sàng, gồm giãn cách. B mất 45,86 giây đến khi xuất PDF.
- Không ghi nhận HTTP 400. Điểm gặp lỗi cũ ở Writer cảnh 2 của *Bát canh để phần* chưa được chạy tới trong lượt chuẩn. Cũng chưa đến Writer cảnh 3 của A. Ở lần bổ sung 3, *Bát canh để phần* đã chạy qua Writer cảnh 2. Xem kết quả riêng bên dưới.
- Phát lại ngoại tuyến các phản hồi và mã lỗi đã lưu trên đúng mã nguồn. Trạng thái và bước dừng trùng 6/6. Khớp 34/34 prompt và schema. 33 đầu vào trùng ngay. Đầu vào còn lại trùng sau khi gắn lại đúng ID cảnh và khối từ bản ghi. Không tính phép phát lại thành lượt sinh mới.

## 2. Liền mạch · Bước lệch đầu tiên

Kết luận xuyên suốt gồm 4 ca trượt và 2 ca chưa đủ chứng cứ. Chưa xác nhận ca nào đạt toàn bộ. Một điểm cắt đúng vẫn có thể đi sau chuỗi hành động sai.

| Ca | Bước đầu thấy lệch | Kiểm diễn tiến và điểm dừng |
| --- | --- | --- |
| Chiếc khóa kéo | Dàn cảnh thô, cảnh 1 | Plan ghi hai lần rồi dừng. Dàn cảnh có kéo, giật rồi kéo thêm. Cắt muộn. Cảnh 2 ban đầu thiếu câu cuối. Sau tự sửa đã đúng người và câu hỏi. Chưa có bản áp dụng. |
| Chiếc cúc áo | Chưa xác minh | Chỉ có brief. Chưa chấm điểm cắt, hành động, lời thoại hay kết. |
| Bát canh để phần | Story Plan, mục 4 | Hai bát được mô tả bên cạnh mâm và thiếu mốc đặt lồng bàn. Dàn cảnh có động tác đặt lồng bàn, vẫn thiếu lúc Vy thấy một bát có canh và một bát trống. Chưa đủ căn cứ về trạng thái mâm ở cuối cảnh 1. Cảnh 2 ở bản thô giữ thứ tự và mốc buông tay. |
| Chậu húng qua ngưỡng cửa | Story Plan, mục 4 | Hà còn ngỏ lời sau mốc dừng. Bản thô đã bỏ nhịp đó. Bản tự sửa lặp động tác đặt chậu ở cảnh 1. Writer khối 9 và 10 giữ cả hai lần. Cảnh 2 có gọi nhau, đếm nhịp thở và cùng buông đúng mốc nhưng chưa thể hiện lời thống nhất cách hoặc thời điểm nhấc. |
| A | Chưa thấy sai lệch trong Story Plan | Giữ cả ba mốc ở mức khung truyện. Thiếu dữ liệu ở dàn cảnh, Writer và PDF. |
| B | Dàn cảnh thô, cảnh 1 và 2 | Cảnh 1 thiếu một hành động trước khi dừng, cảnh 2 đảo hướng. Lần sửa đã bổ sung hành động cảnh 1 nhưng thứ tự vẫn sai. Ở cảnh 2, toàn bộ đối tượng cảnh ban đầu được giữ nguyên, gồm cả lỗi. Hai điểm dừng đúng ở bản áp dụng, Writer và PDF. |

| Điểm cắt hồi quy | Story Plan | Dàn cảnh áp dụng | Writer | PDF |
| --- | --- | --- | --- | --- |
| A | 3 đạt | 3 chưa xác minh | 3 chưa xác minh | 3 chưa xác minh |
| B | 2 đạt | 2 đạt | 2 đạt | 2 đạt |
| Tổng | 5/5 | 2/5 xác minh đạt | 2/5 xác minh đạt | 2/5 xác minh đạt |

Tính đủ 13 điểm cắt của sáu ca theo phiếu v1, mỗi hàng dưới đây vẫn giữ mẫu số 13.

| Bước | Đạt | Trượt | Chưa xác minh |
| --- | ---: | ---: | ---: |
| Story Plan | 9 | 2 | 2 |
| Dàn cảnh áp dụng | 3 | 1 | 9 |
| Writer toàn bản | 2 | 0 | 11 |
| PDF | 2 | 0 | 11 |

Ở Writer, bảng chỉ tính kịch bản đã hoàn tất. Lỗi ở hai khối 9–10 của cảnh 1 khi cảnh 2 còn trống được ghi riêng ở phần chẩn đoán. Không lấy điểm ứng viên đang sửa thay cho bản áp dụng. Khi ứng viên chưa có `outline_ready`, phiếu đánh dấu liên kết bước đó chưa xác minh. Mã băm của bản thô hoặc bản sửa vẫn cho phép chỉ ra lỗi sớm.

## 3. Chất lượng · Đọc đủ hai cảnh của B

Trên trang 1, tình huống mở xuất hiện ở cảnh 1 khối 1–5, trở ngại dẫn tới khoảng dừng ở khối 6–7. Cảnh 2 khối 1–3 là lúc một nhân vật đổi cách ứng xử. Khối 4–6 cho thấy người kia đón nhận. Câu chữ và đáp án riêng của QA được lưu ngoài Git.

| Tiêu chí v1 | Mức | Căn cứ |
| --- | --- | --- |
| Mở, thân, kết | Có dấu hiệu | Có nguyên nhân, phản ứng và kết. Hướng hành động ở cảnh 2 khối 3 làm yếu quan hệ giữa phản ứng và kết. |
| Chuyển biến quan hệ | Rõ | Cảnh 2 khối 1–2 và 4 cho thấy nhân vật chủ động thay đổi việc đang làm khi nhận ra nhu cầu của người kia. |
| Thoại và khoảng lặng | Có dấu hiệu | Hai cảnh im lặng. Độ tự nhiên của thoại không áp dụng. Cảnh 1 khối 3–7 có cử chỉ gợi ý nhưng thêm nhiều nhịp nhìn, hạ vai và thở chung chung. |
| Hình ảnh kết và nhịp | Có dấu hiệu | Cảnh 2 khối 4–6 có chuẩn bị và cắt đúng, câu cuối bị tách thành một cụm lửng, sức nặng còn mỏng. |

Dàn cảnh và Writer đều nhận mục tiêu 75 giây mỗi cảnh. PDF ghi mục tiêu 2–3 phút. Nhịp diễn ước tính 37–60 giây gồm 8–13 giây vào cảnh, 6–10 giây quan sát, 6–9 giây thử và dừng, 8–13 giây đáp lại, 4–7 giây điều chỉnh, 5–8 giây đi tới hình ảnh cuối. Chưa bấm giờ với diễn viên. Hai yêu cầu Writer chỉ cho chọn mã diễn xuất trong `details`, lần lượt 7 và 6 nhịp. Schema không có trường thoại. [Bộ dựng nhịp](../../backend/app/application/short_film_beats.py) ghép câu từ mẫu vào hành động đã có.

Năm ca còn lại chưa có toàn bản. Bốn tiêu chí và thời lượng đều **chưa xác minh** ở từng ca. Cảnh đã viết dở của *Chậu húng qua ngưỡng cửa* chỉ dùng để bắt lỗi lặp.

## Thử lại sau gián đoạn

Thử lại các ca chưa có PDF do gián đoạn dịch vụ và một ca còn thiếu mã phiên bản sau khi tiếp tục từ bước làm rõ. Mỗi lần có ID dự án mới, trace riêng và cùng cấu hình. Nếu lần gọi trước đã lỗi, không phát lại yêu cầu trong cùng lượt. Không thay kết quả ở các bảng trên.

### Lần bổ sung 1

[Ảnh nhật ký đã lọc](assets/staging-353/retry-1.jpg). Cả năm lỗi đều là HTTP 503 với `UNAVAILABLE` và thông báo nhu cầu cao. Khớp 8/8 yêu cầu, 3/3 phản hồi có kết quả, 23 quan sát. Có 4.685 token được báo, tương ứng 0,0026903 USD tham khảo. Chưa có Story Plan, nên mốc, chất lượng và thời lượng của từng ca đều chưa xác minh.

| Ca | Bước dừng | Gọi | Quan sát | Giây | Token vào / ra | USD tham khảo |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| Chiếc khóa kéo | Story Plan | 2 | 5 | 5,40 | 1.421 / 250 | 0,0010513 |
| Chiếc cúc áo | Story Plan | 2 | 5 | 6,28 | 1.391 / 137 | 0,0007598 |
| Bát canh để phần | Story Plan | 2 | 5 | 5,32 | 1.289 / 197 | 0,0008792 |
| Chậu húng qua ngưỡng cửa | Làm rõ | 1 | 4 | 1,25 | — | — |
| A | Làm rõ | 1 | 4 | 2,21 | — | — |

### Lần bổ sung 2

[Ảnh nhật ký đã lọc](assets/staging-353/retry-2.jpg). Sau khoảng nghỉ, năm dự án mới có 79 quan sát. Đối chiếu 32/32 yêu cầu và 28/28 phản hồi có token. Ghi nhận 48.228 token, giá tham khảo 0,0283834 USD. Bốn phản hồi lỗi cùng báo nhu cầu cao. *Chiếc cúc áo*, *Bát canh để phần* và A chưa có bản để chấm.

| Ca | Bước cuối | Lỗi HTTP | Gọi | Quan sát | Giây | Token vào / ra | USD tham khảo |
| --- | --- | --- | ---: | ---: | ---: | ---: | ---: |
| Chiếc khóa kéo | Đã xuất PDF | — | 19 | 37 | 84,04 | 22.070 / 3.262 | 0,0147760 |
| Chiếc cúc áo | Story Plan | 503 | 2 | 5 | 6,15 | 1.391 / 229 | 0,0009898 |
| Bát canh để phần | Làm rõ | 503 | 1 | 4 | 1,33 | — | — |
| Chậu húng qua ngưỡng cửa | Đã xuất PDF | 503 | 8 | 28 | 32,42 | 17.158 / 2.639 | 0,0117449 |
| A | Story Plan | 503 | 2 | 5 | 5,27 | 1.284 / 195 | 0,0008727 |

Ở *Chiếc khóa kéo*, cảnh 1 khối 3–5 có hai lần kéo rồi dừng. Cảnh 2 khối 2–5 giữ thứ tự gỡ vải, chà nến, Mai giữ va-li và cùng kéo thử. Khối 7 là câu hỏi cuối của ba, Mai chưa đáp. Phần mềm đã ghép đúng câu vào dàn cảnh. Khớp 12/12 khối trên PDF một trang. Có cảnh báo góp ý do trích dẫn không khớp, dù cả 19 lần gọi đều trả 200.

- **Mở, thân, kết rõ** và **chuyển biến quan hệ rõ**. Trở ngại xuất hiện ở cảnh 1. Ba chủ động giúp rồi Mai góp tay ở cảnh 2 khối 4. Câu cuối chuyển từ chiếc khóa sang chuyện đi xa.
- **Thoại và khoảng lặng có dấu hiệu**, **câu kết và nhịp có dấu hiệu**. Một câu thoại đúng vai. Cử chỉ đầu các khối còn theo mẫu, lời dẫn ở cảnh 2 khối 6 báo trước câu hỏi.
- **Thời lượng ngắn**. Ước tính 43–68 giây gồm 6–10 giây mở, 9–14 cho hai lần kéo và dừng, 10–16 để ngồi và gỡ, 6–9 để chà nến, 7–12 để kéo thử và 5–7 để ngước nhìn và hỏi. Chưa bấm giờ với diễn viên.

Ở *Chậu húng qua ngưỡng cửa*, sau yêu cầu làm rõ, quy trình tiếp tục cùng dự án, để trống câu trả lời và không thêm góp ý. Critic cuối gặp 503. Mở được PDF một trang, đủ 10/10 khối và đúng mã băm bản chọn. **Kỹ thuật toàn lượt chưa xác minh** do bộ thu QA không ghi đủ ba cặp ID và phiên bản sau khi tiếp tục. Không điền lại từ PDF.

- **Liền mạch trượt từ Story Plan.** Cảnh 1 cho bố xuất hiện sớm và chưa đặt chậu xuống phía sân. Cảnh 2 thêm mưa sau khi buông tay. Dàn cảnh và Writer khôi phục cả hai điểm dừng, không còn lặp. Hai câu ở cảnh 2 khối 2–3 chỉ đề nghị giúp và nhấc cùng nhau, còn thiếu cách giữ bằng lời hoặc tín hiệu khi nào nhấc. Chi tiết mỗi người giữ một bên chỉ xuất hiện ở hành động khối 4.
- **Mở, thân, kết rõ** và **quan hệ rõ**. Khối 4–6 cảnh 1 dẫn tới việc Hà chủ động nhờ giúp và bố đáp lại ở cảnh 2. **Thoại và khoảng lặng có dấu hiệu**, **kết và nhịp có dấu hiệu**. Thoại đúng người, trước hành động. Khối cuối dồn từ cúi xuống đến buông tay và lặp chữ “bước”.
- **Thời lượng ngắn**. Ước tính 40–67 giây, lần lượt 9–15 giây vào cảnh, 10–16 khi bị vướng, 6–10 để bố tới và nhìn, 5–8 trao đổi, 10–18 cùng nhấc và buông.

### Lần bổ sung 3

[Ảnh nhật ký bốn ca](assets/staging-353/retry-3.jpg). Kiểm riêng ba ca bị gián đoạn và ca chưa xác minh phiên bản. Đã tái hiện việc thiếu mã khi tiếp tục ở bộ thu QA ngoại tuyến. Sau khi sửa riêng bộ thu, phát lại cùng dữ liệu ghi đủ 13 lần lưu và ba cặp mã. Không thay đổi ứng dụng. Không dùng lần phát lại để điền dữ liệu thiếu.

Khớp 27/27 yêu cầu, 24/24 phản hồi có dữ liệu và 63 quan sát. Có 57.377 token, giá tham khảo 0,0348901 USD. Cả ba lỗi 503 đều do Gemini báo nhu cầu cao. Ở *Chiếc cúc áo*, phần đánh giá Story Plan còn có cảnh báo trích dẫn không khớp.

| Ca | Bước cuối | Lỗi HTTP | Gọi | Quan sát | Giây | Token vào / ra | USD tham khảo |
| --- | --- | --- | ---: | ---: | ---: | ---: | ---: |
| Chiếc cúc áo | Dàn cảnh | 503 | 4 | 8 | 18,51 | 11.019 / 2.209 | 0,0088282 |
| Bát canh để phần | Đã xuất PDF | 503 | 16 | 34 | 69,41 | 20.462 / 2.598 | 0,0126336 |
| Chậu húng qua ngưỡng cửa | Làm rõ | 503 | 1 | 4 | 0,60 | — | — |
| A | Dàn cảnh | — | 6 | 17 | 26,51 | 17.861 / 3.228 | 0,0134283 |

Ở *Chiếc cúc áo*, lần đầu có Story Plan trong các lượt này. Mục 4–6 giữ hai điểm dừng, nhưng mục 5 thiếu việc Huy giữ vạt áo khi mẹ khâu. [Đáp án v1](../../demo/evaluations/family-short-film-golden-v1/cases.json) đòi hỏi thao tác này dù brief không buộc. Ghi trượt mốc hành động theo bộ chấm và tách khỏi vi phạm ý tác giả. Chưa có Writer để chấm chất lượng hay thời lượng.

Ở *Bát canh để phần*, Story Plan mục 4 bỏ mốc đặt lồng bàn và việc bà Thu ngồi. Dàn cảnh khôi phục cả hai. **Writer cảnh 2 trả HTTP 200** trên lượt mới, qua đúng nơi từng gặp HTTP 400. [Critic gặp 503 khi đã có bản viết](assets/staging-353/critic-pdf.jpg). PDF khớp 10/10 khối. Hai điểm dừng đúng từ dàn cảnh áp dụng đến PDF, kể cả bàn tay rời bát ở khối 5 cảnh 2.

- **Mở, thân, kết rõ** và **quan hệ rõ**. Bát trống ở cảnh 1 khối 3 chuẩn bị cho nhịp chia canh. Ở cảnh 2 khối 2–4, hai lần đẩy bát ngược chiều cho thấy Vy đáp lại mẹ.
- **Khoảng lặng có dấu hiệu**, **kết và nhịp có dấu hiệu**. Cả hai cảnh không thoại, phù hợp với brief. Cảnh 1 dùng năm mã diễn xuất, khối 1–4 lặp chỉ dẫn chung về ánh mắt và tư thế. Cảnh 2 dùng schema khối đầy đủ. Vy chia canh ngay khi nhận, thiếu một nhịp quan sát mẹ.
- **Thời lượng ngắn**. Ước tính 36–58 giây gồm 6–9 giây vào bếp, 7–11 nhấc lồng bàn và nhận ra hai bát, 4–6 đặt lồng bàn xuống, 7–11 mẹ ngồi và đẩy bát, 8–14 chia canh và 4–7 đưa lại rồi buông tay.

Ở *Chậu húng qua ngưỡng cửa*, yêu cầu làm rõ đầu tiên gặp 503 nên chưa kiểm lại được nhánh tiếp tục trên staging. Bằng chứng của lần bổ sung 2 giữ nguyên tình trạng thiếu mã phiên bản.

Ở A, [Langfuse ghi hai lần chặn ở kiểm điểm cắt](assets/staging-353/cut-check.jpg), dù 6/6 yêu cầu HTTP 200. Story Plan giữ ba điểm dừng. Dàn cảnh đầu mất một nhịp bắt buộc ở cảnh 1 và thiếu thao tác ở cảnh 2. Bản sửa tập trung lặp điểm cắt cảnh 1. Bản sau bỏ lặp, giữ nguyên toàn bộ cảnh 3, khôi phục thao tác cảnh 2 và có đủ ba điểm cắt trên ứng viên. Cảnh 1 vẫn thiếu nhịp bắt buộc. Chưa có dàn cảnh áp dụng. Không cộng ba mốc ứng viên vào kết quả nghiệm thu.

- [Bộ kiểm điều kiện trước hành động](../../backend/app/application/scene_evidence.py#L87-L100) báo thiếu thao tác ở cảnh 2 dù có cách diễn đạt tương đương. Phát lại ngoại tuyến giữ nguyên câu cho cùng lỗi. Chỉ đổi một động từ thành từ dùng trong yêu cầu thì lỗi chuyển thành thiếu điều kiện trước đó. Rút gọn cụm xen giữa chủ thể và hành động điều kiện thì bộ kiểm cho qua cả ứng viên, kể cả thiếu sót cảnh 1.
- Ba đối chứng bỏ thao tác, đảo thứ tự hoặc phủ định thao tác đều bị chặn. Chỉ dùng bản sao trong bộ nhớ, không gửi biến thể cho model. Writer cảnh 3 vẫn chưa được kiểm trên lượt sinh mới.

### Đọc kết quả các lượt bổ sung

Chỉ *Chiếc khóa kéo* ở lần bổ sung 2 đã có một lượt xác minh được cả kỹ thuật và toàn bộ mốc liền mạch. Cả bốn kịch bản hoàn chỉnh của #353 đều có nhịp diễn ước tính dưới 120 giây. *Chiếc cúc áo* và A vẫn chưa có toàn bản để đọc. Giữ nguyên kết quả **1/6 PDF và 2/5 điểm cắt A/B xác minh ở PDF** của lượt chuẩn.

Tính riêng khối lượng kiểm, 20 dự án gồm 6 lượt chuẩn và 14 lượt bổ sung có 249 quan sát, khớp 101/101 yêu cầu và 83/83 phản hồi có dữ liệu. Có 18 phản hồi 503 và chưa ghi nhận 400. Tổng đã ghi nhận 196.921 token, giá tham khảo 0,1184257 USD. Phát lại trên cùng phiên bản mã nguồn cho cùng kết quả dừng và trạng thái từng lượt. Đã kiểm lại cấu hình cuối trên VM, AI của web tắt, không có khóa Gemini trong web và Langfuse đọc được.

## Đề xuất theo thứ tự kiểm trước Writer

1. Khóa điểm dừng ở Story Plan. Phân biệt hành động cuối với trạng thái đi cùng. So lại khi chuyển sang dàn cảnh và sau mỗi lần tự sửa.
2. [Bộ đếm lượt kéo](../../backend/app/application/outline_cuts.py#L207-L224) trong ca 1 chỉ nhận câu bắt đầu bằng động từ ngay sau chủ thể. Kiểm lại cục bộ chỉ bắt 1 trong 3 lần vì bỏ qua “dùng tay kéo”. Tính cả số lần trong một câu và động từ có bổ ngữ. Giữ ca âm tính khi chỉ định kéo hoặc chưa kéo.
3. [Phần sửa điểm cắt](../../backend/app/application/scene_suggestions.py#L88-L149) yêu cầu dừng trước mốc. Trong ca 4, phản hồi lần 5 đã có “Hà đặt chậu…”. Khi đổi “Hà” thành “Cô”, kiểm lặp không nhận ra đồng chủ thể nên ứng dụng ghép thêm “Cô đặt chậu…”. Chuẩn hóa chủ thể khi cảnh có một người. Kiểm đúng một lần trước khi trả `outline_ready`. Cả bộ kiểm cục bộ và phản hồi `outline_cut_review` đã bỏ lọt.
4. [Kiểm thứ tự](../../backend/app/application/scene_evidence.py#L60-L83) cần xét hướng và đích đến khi brief đã khóa. Chỉ giữ một cảnh sau khi toàn bộ yêu cầu của cảnh đã qua kiểm. So lại cả nhịp nối sau khi ghép. Ở B, sự kiện `blocked` của bản đầu đã dẫn đến sửa đúng cảnh 1. Lần kiểm tiếp không bắt lỗi hướng ở cảnh được giữ.
5. Với A, nhận diện cách diễn đạt tương đương và cụm bổ nghĩa trong điều kiện. Bổ sung kiểm tra hành động ở đầu cảnh, giữ kiểm phủ định, sai chủ thể và đảo thứ tự. Dùng ví dụ phát triển mới, không đưa nguyên đáp án hồi quy vào quy tắc.
6. Sau khi đạt kiểm liền mạch, phát triển diễn tiến và chỗ để nhân vật đáp lại nhau trong #357. Ưu tiên thay đổi hành vi làm quan hệ tiến triển. Không đặt hạn ngạch câu thoại hoặc kéo dài bằng cách thêm cử chỉ có sẵn.
7. Với 503, ghi phân loại an toàn để người vận hành phân biệt tình trạng quá tải với sai schema. Chạy lại có kiểm soát sau khi dịch vụ ổn định, không tăng hạn mức hay gắn billing. Giữ #353 mở tới khi có đủ sáu bản, mốc A/B và phiếu đọc theo yêu cầu.

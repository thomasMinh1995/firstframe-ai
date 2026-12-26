# Sáu phim gia đình trên staging · Metric v1

## Ngày 15/12/2026 · Sáu dự án mới trên [25be508](https://github.com/thomasMinh1995/firstframe-ai/actions/runs/49449495855)

[Ảnh đối chiếu](assets/staging-353/phase1-1512.png) · [Các bước chạy và chấm](assets/staging-353/phase1-1512.gif) · [Phiếu v1](../testing/metric-v1.md). Dùng lại hai checksum gốc. Mỗi ca có SQLite riêng trên backend staging, tự sinh Story Plan và dàn cảnh, không góp ý tay. Gemini 3.5 Flash-Lite không gắn billing. A/B đã dùng để chỉnh hệ thống nên chỉ tính hồi quy. Tách hoàn toàn khỏi lượt 13/12.

**Chưa nghiệm thu.** Hai PDF mở được, khớp 28/28 khối và đúng mã bản chọn. Chỉ Bát canh đạt liền mạch v1. Ba ca trượt, hai ca chưa đủ bằng chứng. Cả hai phim đều ngắn. Ước lượng hành động và khoảng nghỉ rồi cộng phần thoại tổng hợp Linh 190 đo riêng 9,768 và 6,138 giây. Chưa có đọc diễn với diễn viên.

| Ca | Gửi / quan sát | Giây tạo nháp | Token / USD tham khảo | Mốc ở Plan → đề xuất → PDF | Kết luận v1 |
|---|---:|---:|---:|---|---|
| Khóa kéo | 5 / 15 | 25,09 | 21.779 / 0,0123681 | 2 → 1 và 1 chưa rõ → chưa có | Chặn ghép lời ở dàn cảnh, chưa xác minh liền mạch |
| Cúc áo | 21 / 39 | 93,74 | 28.076 / 0,0156674 | 2 → 2 → 2 | Trượt từ Plan, 55–94 giây |
| Bát canh | 21 / 39 | 91,53 | 27.386 / 0,0147366 | 2 → 2 → 2 | Đạt liền mạch, 45–73 giây |
| Chậu húng, lượt bù | 5 / 16 | 20,63 | 21.375 / 0,0131093 | 2 → 1 và 1 trượt → chưa có | Trượt khi vào cảnh 1 |
| A | 5 / 16 | 21,76 | 22.059 / 0,0138161 | 3 → 3 → chưa có | Kiểm tự động từ chối cử chỉ đúng thứ tự, chưa xác minh toàn luồng |
| B | 5 / 14 | 20,47 | 21.133 / 0,0122425 | 2 → 2 → chưa có | Trượt thứ tự từ đề xuất cảnh 1 |

Đối chiếu cả 62 yêu cầu HTTP 200 với 139 quan sát Langfuse, 141.808 token, giá tham khảo 0,08194 USD. Không có phát lại. Ca 1, 4, A và B đều sinh đề xuất hai lần. Dấu vết bản thô và sửa khớp, chưa có bản áp dụng. A/B đủ 5/5 điểm dừng trên ứng viên cuối, chưa xác minh 5/5 ở từng tầng áp dụng, Writer và PDF. Chỉ ca 2 và 3 qua cổng trước Writer, bốn mốc đều đạt trên cả ba tầng. Các lỗi sau đây được ghi theo bản đã lưu, không dùng bản đối chứng thay kết quả.

- **Khóa kéo.** Mục 6 có câu khóa. Cả hai đề xuất có đúng `closing_speaker` nhưng câu 6 cảnh 2 ghép vị trí va-li với “và ông Phúc cất tiếng hỏi”. [Prompt](https://github.com/thomasMinh1995/firstframe-ai/blob/25be50851d7a2b74676952184f76082a6c2c4948/domains/short-film/prompts/scene_suggestions_prompt.md#L46-L47) giao ứng dụng thêm câu. [Bộ ghép](https://github.com/thomasMinh1995/firstframe-ai/blob/25be50851d7a2b74676952184f76082a6c2c4948/backend/app/application/scene_suggestions.py#L195-L206) từ chối cả hai lần. Thử ngoại tuyến, tách lời dẫn thành câu riêng thì ghép được, đổi sang Mai vẫn bị chặn. Nên nhận diện chủ thể của vế cuối khi rõ nghĩa rồi kiểm lại nguyên văn và mốc cắt.
- **Cúc áo.** Mục 5 và cảnh 2 khối 4 có mẹ khâu nhưng thiếu Huy giữ vạt theo đáp án v1. Cảnh 1 khối 3–5 cho thấy cúc lỏng. Cảnh 2 khối 2, 4, 6 và 9 nối từ xỏ chỉ đến câu hỏi. Huy có đáp lời nhưng chỉ nhìn mẹ làm. Khối 5 lỗi chữ “hayngân ngơ”, khối 7 nói thẳng ý chăm sóc, khối 8 lặp nhìn. Ước lượng cảnh 1 và 2 là 16–29 và 39–65 giây.
- **Bát canh.** Cảnh 1 khối 4 có bát trống. Cảnh 2 khối 3, 5, 7–8 đảo chiều trao bát, Vy chủ động chia và buông tay đúng lúc. Lời mời giúp kết rõ, “múc canh ra bát cho nóng” ở khối 4 khó hiểu. Cảnh 1 khối 3 và 5 lặp việc cầm lồng bàn từ dàn cảnh thô. Ước lượng 17–28 và 28–45 giây.
- **Chậu húng.** IAP ngắt khi trả kết quả đầu. Đã ghép lại đúng mã brief, 47 quan sát, 24 đầu ra có mã băm, 32.590 token, giá tham khảo 0,0176178 USD. Có sự kiện xuất PDF nhưng không còn tệp để đối chiếu. Không ghi đạt. Dự án chạy bù độc lập lệch ở đề xuất thô cảnh 1 câu 2–4, chậu ở xa ngưỡng. Cảnh 2 câu 8 lặp “Dừng khi…” thay cho hành động buông tay cả hai lần. Lần sửa giữ cảnh 1 nhưng chưa khắc phục lỗi ở cảnh 2.
- **A và B.** A giữ đúng cảnh 1 và 3 khi thử lại. Cảnh 2 câu 5–7 đủ thứ tự. Đối chứng ngoại tuyến thay cách diễn đạt tương đương thì cổng nhận, sai chủ thể vẫn bị chặn. B cho thấy trở ngại trước lần thử. Bản hai có thêm chuyển động trong câu cuối nhưng [bộ kiểm](https://github.com/thomasMinh1995/firstframe-ai/blob/25be50851d7a2b74676952184f76082a6c2c4948/backend/app/application/scene_evidence.py#L465-L476) chỉ tìm trong các câu trước. Khi tách các vế vẫn cần kiểm thứ tự.
- **#356.** Kiểm nguồn đã chặn góp ý Gemini ở ca 1, 3, 4. Ca 1 lẫn tên trong lời kể với xưng hô, ca 3 trích sai, ca 4 trích lệch thẻ. Phát lại riêng 18 bản Qwen qua API dev, revision 1 → 2. Hai lượt BK-07 đều đúng 7/7 nhãn và nội dung, bỏ lời tiết lộ và không ép thêm hành động tùy chọn. Ngoài bộ đúng 3/4, câu hỏi với ánh nhìn vẫn bị ghi chưa rõ. 50 kiểm thử Critic đạt.

## Hồ sơ ngày 13/12

Ngày 13/12/2026 · [#353](https://github.com/thomasMinh1995/firstframe-ai/issues/353) · [Deploy a9b0148](https://github.com/thomasMinh1995/firstframe-ai/actions/runs/49069151327/job/150938723207) · [Chạy qua giao diện ở #352](../testing/staging-352-brief-to-pdf.md)

## Kết quả trên 7b1e6f7

[Deploy từ dev](https://github.com/thomasMinh1995/firstframe-ai/actions/runs/49129204005) · [Bảng điểm dừng](assets/staging-353/staging-404.png) · [GIF kỹ thuật, liền mạch và chất lượng](assets/staging-353/staging-404.gif) · [Chi tiết lượt mới](#đợt-bảy-trên-7b1e6f7)

**Chưa nghiệm thu #353 và #357.** [Đợt gần nhất chạy đủ sáu ca](#đợt-sáu-trên-03b988b) có 2/6 PDF và một phim liền mạch. A/B có đủ 5/5 mốc ở đề xuất nhưng sai thứ tự trước Writer. Trên bản mới, đã chạy bốn ca, ba PDF khớp và hai phim liền mạch. Gemini trả HTTP 429 khi bắt đầu sinh dàn cảnh thứ tư. Dừng ở đó, không gắn billing. A/B chưa gửi trên bản mới. Giữ #385 nháp.

| Bản dev | PDF khớp | Liền mạch | Đủ 2–3 phút / bản đo được | Cắt đúng ở PDF | Chưa rõ trên PDF | 503 / 429 | Yêu cầu khớp trace |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| `e920c03` | 1/6 | 1/6 | 0/1 | 2/13 | 11/13 | 34 / 0 | 53/53 |
| `3470629` | 3/6 | 2/6 | 0/3 | 6/13 | 7/13 | 9 / 0 | 79/79 |
| `c10ace5` | 3/6 | 1/6 | 0/3 | 5/13 | 7/13 | 5 / 0 | 73/73 |
| `201cfd2` | 3/6 | 1/6 | 0/3 | 5/13 | 7/13 | 2 / 0 | 76/76 |
| `b19b170` | 3/6 | 1/6 | 0/3 | 6/13 | 7/13 | 0 / 0 | 78/78 |
| `03b988b` | 2/6 | 1/6 | 0/2 | 4/13 | 9/13 | 6 / 0 | 68/68 |
| `7b1e6f7` · dừng sớm | 3/4 | 2/4 | 0/3 | 6/8 | 2/8 | 2 / 1 | 73/73 |

Sáu dòng đầu có đủ sáu dự án mới mỗi đợt. Mẫu số dòng cuối chỉ gồm bốn ca đã bắt đầu. Không gộp điểm giữa hai phiên bản. Cột 2–3 phút chỉ tính các phim có đủ bản đọc. Điểm dừng chưa xác minh được tách riêng. A/B đã dùng để chỉnh bộ kiểm nên chỉ đo hồi quy. Các đợt khác nhau về mã sản phẩm và kết quả sinh. Không thể quy mọi thay đổi điểm số cho riêng một PR.

## Kết quả trước khi sửa P0

**Lượt chuẩn ban đầu trên a9b0148.** Sáu lượt có một PDF khớp bản chọn. B giữ đúng cả hai điểm dừng nhưng sai thứ tự và hướng của hành động từ dàn cảnh. Năm lượt còn lại gián đoạn trước khi xuất. Ở [các lần bổ sung](#thử-lại-sau-gián-đoạn), Writer cảnh 2 của *Bát canh để phần* trả HTTP 200. A dừng trước Writer dù tất cả yêu cầu đều thành công. Giữ nguyên kết quả từng lượt.

[GIF sáu trace](assets/staging-353/steps.gif) · [Writer mới lưu một cảnh](assets/staging-353/partial-writer.jpg) · [PDF sau lỗi góp ý](assets/staging-353/pdf.jpg)

## Cách kiểm lượt chuẩn ban đầu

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

Dàn cảnh và Writer đều nhận mục tiêu 75 giây mỗi cảnh. PDF ghi mục tiêu 2–3 phút. Nhịp diễn ước tính 37–60 giây gồm 8–13 giây vào cảnh, 6–10 giây quan sát, 6–9 giây thử và dừng, 8–13 giây đáp lại, 4–7 giây điều chỉnh, 5–8 giây đi tới hình ảnh cuối. Chưa bấm giờ với diễn viên. Hai yêu cầu Writer chỉ cho chọn mã diễn xuất trong `details`, lần lượt 7 và 6 nhịp. Schema không có trường thoại. [Bộ dựng nhịp](https://github.com/thomasMinh1995/firstframe-ai/blob/a9b0148e5b3e50bae71145ae366fbd8da5283960/backend/app/application/short_film_beats.py) ghép câu từ mẫu vào hành động đã có.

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

- [Bộ kiểm điều kiện trước hành động](https://github.com/thomasMinh1995/firstframe-ai/blob/a9b0148e5b3e50bae71145ae366fbd8da5283960/backend/app/application/scene_evidence.py#L87-L100) báo thiếu thao tác ở cảnh 2 dù có cách diễn đạt tương đương. Phát lại ngoại tuyến giữ nguyên câu cho cùng lỗi. Chỉ đổi một động từ thành từ dùng trong yêu cầu thì lỗi chuyển thành thiếu điều kiện trước đó. Rút gọn cụm xen giữa chủ thể và hành động điều kiện thì bộ kiểm cho qua cả ứng viên, kể cả thiếu sót cảnh 1.
- Ba đối chứng bỏ thao tác, đảo thứ tự hoặc phủ định thao tác đều bị chặn. Chỉ dùng bản sao trong bộ nhớ, không gửi biến thể cho model. Writer cảnh 3 vẫn chưa được kiểm trên lượt sinh mới.

### Đọc kết quả các lượt bổ sung

Chỉ *Chiếc khóa kéo* ở lần bổ sung 2 đã có một lượt xác minh được cả kỹ thuật và toàn bộ mốc liền mạch. Cả bốn kịch bản hoàn chỉnh của #353 đều có nhịp diễn ước tính dưới 120 giây. *Chiếc cúc áo* và A vẫn chưa có toàn bản để đọc. Giữ nguyên kết quả **1/6 PDF và 2/5 điểm cắt A/B xác minh ở PDF** của lượt chuẩn.

Tính riêng khối lượng kiểm, 20 dự án gồm 6 lượt chuẩn và 14 lượt bổ sung có 249 quan sát, khớp 101/101 yêu cầu và 83/83 phản hồi có dữ liệu. Có 18 phản hồi 503 và chưa ghi nhận 400. Tổng đã ghi nhận 196.921 token, giá tham khảo 0,1184257 USD. Phát lại trên cùng phiên bản mã nguồn cho cùng kết quả dừng và trạng thái từng lượt. Đã kiểm lại cấu hình cuối trên VM, AI của web tắt, không có khóa Gemini trong web và Langfuse đọc được.

## Đề xuất sau lượt chuẩn, trước các bản sửa P0

1. Khóa điểm dừng ở Story Plan. Phân biệt hành động cuối với trạng thái đi cùng. So lại khi chuyển sang dàn cảnh và sau mỗi lần tự sửa.
2. [Bộ đếm lượt kéo](https://github.com/thomasMinh1995/firstframe-ai/blob/a9b0148e5b3e50bae71145ae366fbd8da5283960/backend/app/application/outline_cuts.py#L207-L224) trong ca 1 chỉ nhận câu bắt đầu bằng động từ ngay sau chủ thể. Kiểm lại cục bộ chỉ bắt 1 trong 3 lần vì bỏ qua “dùng tay kéo”. Tính cả số lần trong một câu và động từ có bổ ngữ. Giữ ca âm tính khi chỉ định kéo hoặc chưa kéo.
3. [Phần sửa điểm cắt](https://github.com/thomasMinh1995/firstframe-ai/blob/a9b0148e5b3e50bae71145ae366fbd8da5283960/backend/app/application/scene_suggestions.py#L88-L149) yêu cầu dừng trước mốc. Trong ca 4, phản hồi lần 5 đã có “Hà đặt chậu…”. Khi đổi “Hà” thành “Cô”, kiểm lặp không nhận ra đồng chủ thể nên ứng dụng ghép thêm “Cô đặt chậu…”. Chuẩn hóa chủ thể khi cảnh có một người. Kiểm đúng một lần trước khi trả `outline_ready`. Cả bộ kiểm cục bộ và phản hồi `outline_cut_review` đã bỏ lọt.
4. [Kiểm thứ tự](https://github.com/thomasMinh1995/firstframe-ai/blob/a9b0148e5b3e50bae71145ae366fbd8da5283960/backend/app/application/scene_evidence.py#L60-L83) cần xét hướng và đích đến khi brief đã khóa. Chỉ giữ một cảnh sau khi toàn bộ yêu cầu của cảnh đã qua kiểm. So lại cả nhịp nối sau khi ghép. Ở B, sự kiện `blocked` của bản đầu đã dẫn đến sửa đúng cảnh 1. Lần kiểm tiếp không bắt lỗi hướng ở cảnh được giữ.
5. Với A, nhận diện cách diễn đạt tương đương và cụm bổ nghĩa trong điều kiện. Bổ sung kiểm tra hành động ở đầu cảnh, giữ kiểm phủ định, sai chủ thể và đảo thứ tự. Dùng ví dụ phát triển mới, không đưa nguyên đáp án hồi quy vào quy tắc.
6. Sau khi đạt kiểm liền mạch, phát triển diễn tiến và chỗ để nhân vật đáp lại nhau trong #357. Ưu tiên thay đổi hành vi làm quan hệ tiến triển. Không đặt hạn ngạch câu thoại hoặc kéo dài bằng cách thêm cử chỉ có sẵn.
7. Với 503, ghi phân loại an toàn để người vận hành phân biệt tình trạng quá tải với sai schema. Chạy lại có kiểm soát sau khi dịch vụ ổn định, không tăng hạn mức hay gắn billing. Giữ #353 mở tới khi có đủ sáu bản, mốc A/B và phiếu đọc theo yêu cầu.

## Đánh giá lại sau khi sửa P0

[14 lần triển khai đầu](assets/staging-353/workflow.gif) · [Các thay đổi của #357](assets/staging-353/workflow.png) · [Ba lần triển khai #400–402](assets/staging-353/deployment.gif) · [Ảnh chốt #402](assets/staging-353/deployment.png) · [Triển khai #403–404](assets/staging-353/deploy-p0.gif) · [Tổng hợp 19 PR](assets/staging-353/deploy-p0.png)

[Plan và kết quả từng PR](../plans/staging-screenplay-reliability/plan.md) · [#356](https://github.com/thomasMinh1995/firstframe-ai/issues/356) · [#357](https://github.com/thomasMinh1995/firstframe-ai/issues/357)

Giữ sáu brief, kiểm lại checksum và dùng cùng cấu hình Gemini miễn phí như lượt chuẩn. Mỗi đợt bắt đầu với sáu dự án mới. Trong một đợt, chỉ thay đổi phần phản hồi tự động khi sửa dàn cảnh. Giữ cùng cấu hình đo qua các đợt, thay đổi chỉ dẫn sản phẩm theo PR được triển khai, không dùng kết quả tốt của đợt sau thay cho đợt trước. Chỉ tiếp tục từ lần gọi có lỗi 503 mà nhà cung cấp xác nhận `UNAVAILABLE` và ứng dụng cho phép tiếp tục. Kịch bản kiểm thử chờ ít nhất 20, 45, 90 giây cho cùng yêu cầu, tối đa sáu lần tiếp tục mỗi ca. Tôn trọng giới hạn 24 lần gọi. Không tự gửi lại khi kết quả chưa rõ hoặc gặp 429. Không thay đổi thiết lập web hay billing.

### #356 · Góp ý của Critic

[Xem ba bước đối chiếu góp ý](assets/staging-353/critic.gif) · [Bảng tĩnh BK-07](assets/staging-353/critic.png)

Kiểm BK-07 theo [#291](https://github.com/thomasMinh1995/firstframe-ai/pull/291) qua API cục bộ với Qwen 3.5 9B Q4_K_M, tắt suy luận và dùng nhiệt độ 0. Đây là thử nghiệm riêng, không đưa vào số liệu Gemini của sáu ca.

| Phiên bản | Nhãn | Nội dung người dùng thấy | Sai khác |
| --- | ---: | ---: | --- |
| 3f8bf29 với tham số so sánh | 3/7 | 3/7 | Bốn phản hồi bị chặn. |
| Bản thử trước khi thu hẹp đoạn cần xóa, hai lượt | 7/7 | 6/7 | Bản sửa bỏ cả hành động cất hộp mà tác giả giữ. |
| Bản đã đưa vào #389, hai lượt | 7/7 | 7/7 | Mỗi lượt gọi sáu lần. Mâu thuẫn trực tiếp được hỏi lại trước khi gọi. |

Ở ca **reveal**, đề xuất chỉ bỏ lời làm lộ bí mật. Ở **permission-absent**, Critic chấp nhận thiếu đạo cụ tùy chọn. Với hai tình huống tùy chọn, mô hình vẫn trỏ vào tiêu đề hoặc logline. Ứng dụng chọn lại đúng thẻ có dẫn chứng, so bản nguồn và thử áp dụng trước khi hiển thị. Bốn tình huống ngoài BK-07 đạt 3/4 nhãn. Một câu hỏi để mở vẫn được đánh dấu chưa rõ. Ứng dụng chặn việc hỏi lại điều tác giả muốn giữ kín.

### Sau #391 · Một ca xuất được PDF

Nền [e920c03](https://github.com/thomasMinh1995/firstframe-ai/actions/runs/49090113624). Trên sáu trace, 53/53 lần gọi khớp đầu vào, prompt và schema. Khớp 19/19 phản hồi có kết quả, 7/7 bản trung gian dàn cảnh và 203 quan sát. Tổng 64.287 token có số liệu, 0,0407449 USD tham khảo. Không ghi nhận HTTP 400. Có 34 lần 503, bao gồm một lần góp ý sau khi đã có bản viết. Đã tiếp tục 28 lần sau 503 xác nhận, tổng thời gian chờ theo lịch là 1.135 giây. Lần xác thực lại Cloud Shell trước ca 3 chưa gửi yêu cầu đến model. Không chạy lại hai ca đầu.

| Ca | Gọi / 503 | Quan sát | Tạo nháp (s) | Token vào / ra | USD tham khảo | Bước cần xem đầu tiên |
| --- | ---: | ---: | ---: | ---: | ---: | --- |
| Chiếc khóa kéo | 15 / 7 | 54 | 216,98 | 17.899 / 3.582 | 0,0143247 | Dàn cảnh thô thiếu câu khóa. Tự bổ sung đúng nhưng lặp động từ hỏi ở lời dẫn. Sau đó góp ý kịch bản lỗi 503. |
| Chiếc cúc áo | 6 / 5 | 21 | 188,01 | 1.391 / 184 | 0,0008773 | Bốn lần gọi Story Plan trả 503. |
| Bát canh để phần | 4 / 4 | 16 | 159,68 | — | — | Bốn lần gọi làm rõ trả 503. |
| Chậu húng qua ngưỡng cửa | 9 / 6 | 31 | 244,49 | 10.695 / 1.794 | 0,0076935 | Khi lưu Story Plan, mục 5 mất nhịp ông Bình thấy con đang giữ chậu rồi sang đỡ. Dàn cảnh trả 503. |
| A | 10 / 7 | 36 | 264,93 | 10.947 / 1.975 | 0,0082216 | Story Plan giữ 3/3 mốc. Dàn cảnh hết lượt tiếp tục sau 503. |
| B | 9 / 5 | 45 | 201,20 | 13.601 / 2.219 | 0,0096278 | Mục 5 của Story Plan mất nguyên nhân trước khi đổi hành động. Ứng viên lặp mốc, bộ kiểm cũng bắt nhầm hai thao tác. Khi gọi sửa nhận 503. |

- **Liền mạch** đạt một ca, trượt hai ca từ điểm vào cảnh 2, ba ca thiếu dữ liệu. Story Plan xác minh được 9/13 điểm dừng, gồm A/B 5/5. Từ dàn cảnh áp dụng qua Writer đến PDF chỉ xác minh 2/13 mỗi bước, cả 5 mốc A/B chưa có bản áp dụng. Ở B, bốn bản thô là cùng một kết quả được dùng lại, không phải bốn đầu ra độc lập.
- **Chất lượng** chỉ chấm được *Chiếc khóa kéo*. PDF một trang khớp 16/16 khối, có bốn câu thoại. Cảnh 1 khối 2–5 cho thấy hai lần kéo rồi dừng. Cảnh 2 khối 2–8 chuyển từ tự xoay xở sang nhờ ba và cùng kéo. Khối 9–11 chuẩn bị câu hỏi giờ đi rồi cắt, không có lời đáp. Mở–thân–kết, quan hệ và nhịp kết rõ. Thoại ở mức có dấu hiệu vì còn lặp từ và giải thích điều vừa thấy. Ước lượng 56–85 giây, trong đó 9,77 giây lời đọc. Dài hơn 43–68 giây của bản có sẵn trước sửa, vẫn ngắn so với 120–180 giây.
- **Tái hiện ngoại tuyến** trên cùng phản hồi. Bản sửa bỏ lời dẫn hỏi thừa, giữ chi tiết Mai buông vai trước khi ba bước tới. Ở ca 4, lấy lại hai câu từ brief, giữ phần kết. Không tính đây là lượt sinh mới hoặc PDF mới.

### Sau #393 · Ba bản PDF khớp, hai ca liền mạch

Nền [3470629](https://github.com/thomasMinh1995/firstframe-ai/actions/runs/49099086225). Kiểm lại 6/6 dự án. Khớp 79/79 yêu cầu, 70/70 phản hồi có dữ liệu và 19/19 bản trung gian dàn cảnh với 199 quan sát Langfuse. Ghi nhận 139.334 token, 0,0824276 USD tham khảo. Chín lần 503, không có 400. Tám lần tiếp tục, 210 giây chờ theo lịch. Ba ca không có PDF đều nhận HTTP 200 cho tất cả yêu cầu.

| Ca | Gọi / 503 | Quan sát | Tạo nháp (s) | Token vào / ra | USD tham khảo | Bước cần xem đầu tiên |
| --- | ---: | ---: | ---: | ---: | ---: | --- |
| Chiếc khóa kéo | 24 / 4 | 60 | 200,45 | 26.616 / 3.445 | 0,0165973 | Dàn cảnh thô chưa có câu cuối. Sau sửa tự động giữ nguyên cảnh 1, chèn câu vào cảnh 2. Critic chạm giới hạn 24 lần gọi. |
| Chiếc cúc áo | 23 / 4 | 54 | 194,62 | 22.370 / 2.840 | 0,0138110 | Story Plan mục 5 thiếu phần người con góp tay so với v1. 503 ở Writer cảnh 2, sau đó viết tiếp và giữ nguyên cảnh 1. |
| Bát canh để phần | 14 / 1 | 31 | 59,46 | 19.740 / 2.902 | 0,0131770 | Story Plan nhắc lại cùng yêu cầu. Không lặp hành động trong dàn cảnh. 503 ở lượt góp ý kịch bản. |
| Chậu húng qua ngưỡng cửa | 8 / 0 | 23 | 33,08 | 17.955 / 2.811 | 0,0124140 | Dàn cảnh đầu có cả cử chỉ và mốc đặt chậu trong một câu. Khi sửa, bản thay thế mất dấu và lặp điểm dừng. Writer cảnh 2 không giữ đủ hai lượt lời. |
| A | 5 / 0 | 16 | 20,56 | 17.317 / 3.109 | 0,0129676 | Ứng viên dàn cảnh đưa hành động cần chờ lên sớm. Thứ tự tiếp theo sai. Bộ kiểm còn báo thiếu một yêu cầu đã có. |
| B | 5 / 0 | 15 | 20,19 | 16.869 / 3.360 | 0,0134607 | Dàn cảnh thiếu hành động dẫn tới điểm dừng. Khi ghép lại, bộ kiểm bỏ sót lỗi hướng ở một cảnh và bắt nhầm chủ thể ở cảnh kia. |

**Kỹ thuật.** Ba PDF có 45/45 khối khớp. Đọc lại từ trình kết xuất, so toàn văn gồm tiêu đề Story Plan đã chọn, dòng thời lượng, đầu cảnh, lời kể và tên người nói. Chỉ chuẩn hóa Unicode và khoảng trắng, bỏ số trang. Phim 3 có tên xuất *Bát Canh Đêm* khác tên dự án, brief không khóa tiêu đề. Ở phim 2, mã băm cảnh 1 giống nhau trước và sau khi tiếp tục từ lần gọi 10. Ở phim 1, 12 yêu cầu sau Writer dành cho góp ý từng khối. Góp ý chưa xong khi chạm giới hạn, vẫn chọn và xuất được bản đã lưu.

| Phần kiểm | Story Plan | Đề xuất cuối | Dàn cảnh áp dụng | Writer | PDF |
| --- | --- | --- | --- | --- | --- |
| Điểm cắt 6 ca | 13/13 | 10 đạt, 3 trượt | 7 đạt, 1 trượt, 5 chưa xác minh | 6 đạt, 7 chưa xác minh | 6 đạt, 7 chưa xác minh |
| A/B | 5/5 | 3 đạt, 2 trượt ở ứng viên chưa duyệt | 5 chưa xác minh | 5 chưa xác minh | 5 chưa xác minh |

**Liền mạch.** Ca 1 và 3 đạt. Ca 2 đủ cả hai mốc cắt nhưng trượt hành động thứ hai của cảnh 2 theo v1. Phiếu yêu cầu Huy cùng giữ vạt áo. Brief chỉ mô tả mẹ khâu, không nói Huy cùng giữ. Giữ nguyên cách chấm, đánh dấu điểm lệch giữa đầu vào và đáp án. Không dùng đáp án để ép sinh chi tiết. Ở ca 4, cảnh 1 câu 7–8 ở bản áp dụng lặp hành động đặt. Cảnh 2 có câu đề nghị và đáp ở phản hồi từ model, bộ kiểm loại mất lời xác nhận. A/B trượt ở dàn cảnh trước Writer. Chỉ dùng bản thô để truy lỗi, không dùng thay bản duyệt.

**Đọc diễn theo v1.** Mỗi dòng đọc theo thứ tự mở–thân–kết, chuyển biến quan hệ, thoại hoặc khoảng lặng, nhịp kết. Cảnh không có thoại không chấm độ tự nhiên của giọng. Ba ca còn lại thiếu toàn bản nên không chấm nội dung và thời lượng.

| Ca | Bằng chứng trên Writer và PDF | Bốn nhận xét | Lời đọc · Tổng ước tính |
| --- | --- | --- | --- |
| Chiếc khóa kéo | Cảnh 1 khối 4–8, hai lần kéo rồi dừng. Cảnh 2 khối 3 Mai nói tự làm được, khối 4–9 theo dõi, hỏi về nến rồi góp tay. Khối 10–12, khóa thông, hành lý vẫn trong nhà, cha hỏi rồi cắt. Cách gọi bộ phận kéo ở khối 8 còn mơ hồ. | Rõ · Rõ · Có dấu hiệu · Rõ | 3 câu, 5,34 s · 64–103 s so với 43–68 s trước sửa |
| Chiếc cúc áo | Cảnh 1 khối 3–5 thấy cúc rồi thả. Cảnh 2 khối 1–4 mẹ ngồi xuống, nói câu khó hiểu về việc ngồi rồi tự xỏ chỉ và khâu. Khối 6–7, áo trở lại bàn trước câu hỏi. Thiếu phản ứng từ Huy. | Có dấu hiệu · Chưa rõ · Chưa rõ · Có dấu hiệu | 2 câu, 5,47 s · 48–82 s, trước sửa chưa có toàn bản |
| Bát canh để phần | Cảnh 1 khối 3–5 có bát trống. Cảnh 2 khối 3–6 mẹ đẩy canh, Vy chia đôi và đẩy lại một phần. Khối 7–8 lời mẹ hơi thừa trước khi con thả tay, hai người chưa ăn. | Rõ · Rõ · Có dấu hiệu · Rõ | 3 câu, 4,53 s · 46–74 s so với 36–58 s trước sửa |

Ba bản đều ngắn so với 120–180 giây. Dùng giọng Linh 190 từ/phút cho thoại, ước lượng thao tác và khoảng lặng theo khối. Chưa có buổi diễn bấm giờ hay chấm mù độc lập. Các phép so sánh sử dụng bản có sẵn gần nhất có đủ chữ, không phải cặp thử nghiệm chỉ thay một biến.

### Sau #396 · Ba PDF khớp, một ca đạt liền mạch

Nền [c10ace5](https://github.com/thomasMinh1995/firstframe-ai/actions/runs/49108558020). Tạo sáu dự án mới. Phiên Cloud Shell tạm hết hạn trước khi bắt đầu, đã nối lại và kiểm billing. Không có lần gọi Gemini nào trong bước nối lại. Khớp 73/73 yêu cầu, 68/68 phản hồi có dữ liệu và 25/25 bản trung gian với 187 quan sát trên sáu trace. Tổng 144.436 token, 0,0865784 USD tham khảo. Năm lần 503, bốn lần tiếp tục, 80 giây chờ theo lịch. Không có 400. Giữ nguyên mã băm của cảnh đã viết trước lỗi 503 khi viết cảnh sau của phim 1.

| Ca | Gọi / 503 | Quan sát | Tạo nháp (s) | Token vào / ra | USD tham khảo | Bước cần xem đầu tiên |
| --- | ---: | ---: | ---: | ---: | ---: | --- |
| Chiếc khóa kéo | 16 / 4 | 55 | 126,07 | 24.100 / 3.478 | 0,0159250 | Dàn cảnh lần hai chép chỉ dẫn. Lời dẫn hợp lệ của lần đầu đã bị từ chối. Đoạn cuối vẫn đúng người, đúng điểm cắt. |
| Chiếc cúc áo | 20 / 1 | 41 | 102,54 | 23.048 / 3.483 | 0,0156219 | Story Plan mục 5 nhặt chỉ thay vì xỏ chỉ. Dàn cảnh sửa. Vẫn thiếu hành động phối hợp theo v1. |
| Bát canh để phần | 22 / 0 | 40 | 95,09 | 24.016 / 2.863 | 0,0143623 | Dàn cảnh cảnh 2 câu 3 đưa thêm bát. Writer còn cho con mời mẹ ngồi sau khi mẹ đã ngồi. |
| Chậu húng qua ngưỡng cửa | 5 / 0 | 19 | 19,48 | 17.627 / 2.608 | 0,0118081 | Mở từ giữa sân. Hai lượt phối hợp bị báo thiếu dù có lời trước khi nhấc. Lượt sửa thay phần kết bằng chỉ dẫn. |
| A | 5 / 0 | 16 | 25,04 | 18.185 / 4.777 | 0,0173980 | Dàn cảnh cho phản ứng xác nhận trước cảnh được giao, lượt sửa hỏng dấu ở động từ chính. Vẫn giữ bản sửa của cảnh cuối. |
| B | 5 / 0 | 16 | 19,63 | 17.802 / 2.449 | 0,0114631 | Thứ tự thử rồi gặp trở ngại vẫn đảo ở cảnh một sau khi sinh lại. Cảnh hai tự sửa được điểm chạm. |

**Kỹ thuật.** Ba PDF mỗi tệp một trang. Khớp 42/42 khối và toàn văn. Cả ba ca dừng ở dàn cảnh đều nhận đủ 5 phản hồi HTTP 200 từng ca. Ở phim 1, lỗi 503 cuối khi góp ý không cản chọn bản và xuất PDF.

| Phần kiểm | Story Plan | Đề xuất cuối | Dàn cảnh áp dụng | Writer | PDF |
| --- | --- | --- | --- | --- | --- |
| Điểm cắt 6 ca | 13/13 | 11 đạt, 2 trượt | 5 đạt, 1 trượt, 7 chưa xác minh | 5 đạt, 1 trượt, 7 chưa xác minh | 5 đạt, 1 trượt, 7 chưa xác minh |
| A/B | 5/5 | 5 mốc nhận diện được trên bản bị chặn | 5 chưa xác minh | 5 chưa xác minh | 5 chưa xác minh |

**Liền mạch.** Chỉ phim 1 đạt các mốc bắt buộc. Câu chỉ dẫn chép từ brief không mô tả một lần kéo thực sự, vẫn là lỗi nội dung. Phim 2 đủ mốc dừng nhưng thiếu thao tác ở Story Plan và chi tiết Huy giữ áo của v1. Phim 3 chuyển canh từ một bát to sang hai bát nhỏ. Động tác buông tay đúng nhưng sai trạng thái hai bát khi cắt. Ca 4, A, B có vấn đề từ dàn cảnh, thiếu nguồn để chấm Writer và PDF. Phân biệt lỗi dàn cảnh với phản hồi sai của bộ kiểm ở ca 4.

| Ca | Bằng chứng trên Writer và PDF | Mở–thân–kết · Quan hệ · Lời hoặc lặng · Nhịp kết | Thoại · Ước lượng diễn |
| --- | --- | --- | --- |
| Chiếc khóa kéo | Cảnh 1 khối 2–6 giữ hai lần kéo. Cảnh 2 khối 2–7 ba giúp, hai người cùng thử. Khối 8 là chỉ dẫn ngay trước câu cuối ở 9. Ba nói cả ba câu. Các phản ứng đề xuất ở cảnh 1 tự thêm họ tên nên bộ lọc loại cả 12. | Có dấu hiệu · Có dấu hiệu · Có dấu hiệu · Có dấu hiệu | 3 câu, 6,60 s · 42–67 s |
| Chiếc cúc áo | Cảnh 1 khối 1 có thêm ly. Cảnh 2 khối 2–3 Huy từ chối, khối 4 mẹ tự khâu. Khối 5–7 con đồng ý cầm áo nhưng mẹ đặt xuống. Khối 8 dừng đúng câu. | Có dấu hiệu · Có dấu hiệu · Chưa rõ · Có dấu hiệu | 5 câu, 10,63 s · 61–98 s |
| Bát canh để phần | Cảnh 1 khối 3–6 thấy bát trống. Cảnh 2 khối 3–7 con đáp lại qua việc chia canh. Ở khối 2 và 6 lời mời đến sau hành động. Khối 9 dừng đúng động tác. | Rõ · Rõ · Chưa rõ · Có dấu hiệu | 4 câu, 5,62 s · 42–70 s |

Ba bản còn ngắn. Ca 2 và 3 có đối đáp nhưng thời điểm chưa tự nhiên. Phát lại ngoại tuyến phản hồi của ca 1 sau khi sửa cách hiểu lời dẫn, dàn cảnh đầu đủ để gửi kiểm, giữ ánh nhìn trước câu hỏi. Bản chép chỉ dẫn bị chặn. Chưa tính thao tác này là một lần chạy mới.

Phát lại trên máy QA sau khi sửa cách hiểu hai lượt nói, ca 4 tới bước cần kiểm dàn cảnh bằng mô hình ở ngay đề xuất đầu. Hai ca hồi quy tiếp tục bị chặn. Cảnh hai ca 2 còn trao đổi về việc tự lo và câu hỏi cuối của mẹ, bỏ lời hứa cầm áo. Ca 3 giữ lời xin tự múc và lời mời ăn, bỏ lời mời ngồi sau khi ngồi và lời đề nghị chia sau khi chia. Không lấy các bản phát lại để thay PDF đã chấm.

### Sau #399 · Hai lỗi dịch vụ đã được tiếp tục, ba ca dừng ở dàn cảnh

Nền [201cfd2](https://github.com/thomasMinh1995/firstframe-ai/actions/runs/49114112482). Khớp 76/76 lần gửi, 74/74 phản hồi có dữ liệu và 19/19 bản trung gian với 168 quan sát trên sáu trace, 147.704 token và 0,0884102 USD tham khảo. Không có 400 hay 429. Hai lỗi 503 ở dàn cảnh phim 1 và Writer cảnh một phim 3, tổng chờ theo lịch 40 giây. Cloud Shell mất xác thực khi đọc billing trước khi gửi ca 2. Kiểm lại billing và SHA, giữ nguyên hồ sơ ca 1 rồi chỉ chạy tiếp ca 2–6. Không dùng dàn cảnh cũ hoặc góp ý thủ công.

| Ca | Gọi / 503 | Quan sát | Tạo nháp (s) | Token vào / ra | USD tham khảo | Bước cần xem đầu tiên |
| --- | ---: | ---: | ---: | ---: | ---: | --- |
| Chiếc khóa kéo | 21 / 1 | 42 | 108,35 | 24.520 / 3.758 | 0,0167510 | Dàn cảnh đầu thiếu câu hỏi. Hệ thống đặt lại đúng câu trước bước kiểm. Năm lời của con đều có tên con ở đầu nên bị loại. |
| Chiếc cúc áo | 18 / 0 | 36 | 77,03 | 23.249 / 3.811 | 0,0165022 | Story Plan mục 5 xỏ chỉ đúng, thiếu Huy giữ vạt áo theo đáp án. Điều này không có trong brief. Câu khóa được khôi phục trước khi duyệt dàn cảnh. |
| Bát canh để phần | 22 / 1 | 44 | 112,26 | 24.220 / 3.219 | 0,0153135 | Cảnh 2 câu 3 của dàn cảnh cần ba bát. Khâu kiểm trả rỗng. Khối 2 ở Writer vẫn mời mẹ vào ngồi khi đã ngồi. |
| Chậu húng qua ngưỡng cửa | 5 / 0 | 16 | 19,88 | 18.180 / 3.024 | 0,0130140 | Dàn cảnh cho đi vài bước từ sân vào thay vì đặt chậu sát ngưỡng. Đề xuất sau giữ cảnh 1 và chép chỉ dẫn vào cuối cảnh 2. |
| A | 5 / 0 | 15 | 20,72 | 19.076 / 3.648 | 0,0148428 | Lời xin ở cảnh đầu bị bỏ sót khi kiểm. Thao tác kết xuất hiện sớm rồi lặp, chưa liền mạch. Cảnh giữa được sửa đúng thứ tự. |
| B | 5 / 0 | 15 | 19,39 | 18.414 / 2.585 | 0,0119867 | Mục 1 của plan mâu thuẫn về nguyên nhân với mục 3–4. Dàn cảnh cảnh 1 lộ trở ngại trước khi thử. Cảnh 2 đã hết lặp. |

**Kỹ thuật.** Ba PDF mỗi tệp một trang, mở được, khớp toàn văn và 38/38 khối của bản chọn. Mỗi ca dừng trước Writer đã nhận đủ năm phản hồi HTTP 200. Các lỗi kiểm nguồn góp ý ở ca 1–4 và B được ghi riêng. Không tự áp dụng gợi ý bị chặn.

**Liền mạch.** Chỉ ca 1 đạt. Trong 13 điểm dừng, đúng 13 ở Story Plan, 10 trên đề xuất cuối, 5 ở từng chặng dàn cảnh đã áp dụng, Writer và PDF. Mỗi chặng sau có 1 điểm trượt và 7 điểm chưa xác minh. A/B đúng 5/5 ở Story Plan, 4/5 trên đề xuất bị chặn, chưa xác minh cả 5 ở từng chặng còn lại. Không có căn cứ để tính một điểm dừng đạt nếu chỉ có câu cuối đúng mà đã diễn chính hành động đó trước thứ tự đã chốt.

**Chất lượng bản đọc.** Ba ca sau không có kịch bản hoàn chỉnh để nhận xét diễn tiến hoặc đo thời lượng.

| Ca | Mở, diễn tiến và nhịp cuối | Mở–thân–kết · Quan hệ · Lời hoặc lặng · Nhịp kết | Thoại · Ước lượng diễn |
| --- | --- | --- | --- |
| Chiếc khóa kéo | Cảnh 1 khối 3–5 xếp đồ, kẹt rồi dừng. Cảnh 2 khối 3–7 ba giúp, con góp tay, ba hỏi ở khối 8. Còn khó hiểu vì sao đi. | Có dấu hiệu · Rõ · Có dấu hiệu · Rõ | 1 câu, 1,27 s · 52–87 s |
| Chiếc cúc áo | Cảnh 1 khối 3–4 thấy cúc lỏng rồi buông. Cảnh 2 khối 2–7 mẹ nhận ra, khâu, mời thử, đặt áo và hỏi. Huy không đáp bằng lời hay hành động trong cảnh 2. | Có dấu hiệu · Chưa rõ · Có dấu hiệu · Có dấu hiệu | 3 câu, 6,34 s · 53–88 s |
| Bát canh để phần | Cảnh 1 khối 4 thấy bát trống. Cảnh 2 khối 3–8 con chia lại sau khi mẹ đẩy bát. Thừa một bát, lặp từ ở khối 4. Khối 7 chen giữa đặt và buông. | Rõ · Rõ · Chưa rõ · Có dấu hiệu | 3 câu, 8,91 s · 49–79 s |

### Đợt năm trên b19b170

[Triển khai](https://github.com/thomasMinh1995/firstframe-ai/actions/runs/49122148077) · [Ảnh điểm dừng](assets/staging-353/score.png) · [GIF đọc ba lớp](assets/staging-353/score.gif)

Đối chiếu sáu trace, 164 quan sát, 78/78 lần gọi trả HTTP 200, 20/20 dàn cảnh trung gian, 147.047 token và 0,0842047 USD tham khảo. Không có lần gửi lại do lỗi dịch vụ. Đã kiểm Gemini không gắn billing trước và sau đợt.

| Ca | Gọi / 503 | Quan sát | Tạo nháp (s) | Token vào / ra | USD tham khảo | Bước cần xem đầu tiên |
| --- | ---: | ---: | ---: | ---: | ---: | --- |
| Chiếc khóa kéo | 23 / 0 | 41 | 99,79 | 25.769 / 3.309 | 0,0160032 | Dàn cảnh cảnh 1 câu 3–5 nêu chỗ mắc sau lần kéo thứ hai. Đáp án v1 yêu cầu lần đầu đã mắc, chi tiết không tách rõ trong brief. Câu cuối được đặt lại trước khi kiểm. |
| Chiếc cúc áo | 20 / 0 | 38 | 86,34 | 23.998 / 3.377 | 0,0156419 | Story Plan mục 1 và 4 chưa thống nhất vị trí áo. Dàn cảnh giữ bàn nhưng thiếu Huy giữ vạt, một đòi hỏi riêng của đáp án. Writer đổi vai ở khối 2 cảnh 2. |
| Bát canh để phần | 20 / 0 | 38 | 86,13 | 23.845 / 3.062 | 0,0148085 | Không thấy lệch mốc. Dàn cảnh cảnh 1 câu 2 và 5 gán sự mệt mỏi cho áo rồi lặp động tác cầm. Cảnh 2 dùng đúng hai bát. |
| Chậu húng qua ngưỡng cửa | 5 / 0 | 16 | 19,81 | 17.855 / 2.650 | 0,0119815 | Dàn cảnh cảnh 2 câu 9 chứa chỉ dẫn. Bản sửa giữ nguyên cảnh 1 nhưng đánh mất việc đặt ở câu 8. Dừng đúng ở cổng kiểm. |
| A | 5 / 0 | 15 | 19,75 | 18.918 / 3.008 | 0,0131954 | Bản đầu có ý định nhưng thiếu lời xin và đảo thứ tự ở cảnh 2. Bản sửa đã có lời xin gián tiếp ở câu 2. Bộ kiểm vẫn báo thiếu, chưa thể xác minh chặng sau. |
| B | 5 / 0 | 16 | 19,59 | 18.439 / 2.817 | 0,0125742 | Plan giữ thứ tự, dàn cảnh cảnh 1 câu 2 tiết lộ trở ngại sớm. Sửa tự động giữ mốc cảnh 2 nhưng chưa sửa lỗi cảnh 1. Chặn trước Writer. |

Mốc đúng ở Story Plan là 12/13, một chưa rõ. Đề xuất cuối đạt 12/13, trượt ở cảnh 2 của chậu húng. Áp dụng → Writer → bản chọn → PDF đều đạt 6/13, 7 chưa kiểm. A/B đúng 5/5 trên plan và đề xuất, chưa có mốc kiểm được sau đó. Đạt ba PDF khớp đủ 42 khối, ba trang. Bốn ca trượt liền mạch, một đạt, A chưa đủ căn cứ.

| Ca | Mở, chuyển biến và kết trên bản chọn | Mạch · Tương tác · Thoại · Kết | Lời · Đọc · Tổng ước tính |
| --- | --- | --- | --- |
| Chiếc khóa kéo | Khối 3–5 cảnh 1 chậm cho thấy vướng. Cảnh 2 khối 1–7 ba nhận việc, 8–9 lặp kết quả rồi 10 hỏi. Hai câu ở 4 và 6 bình luận muộn. | Có dấu hiệu · Có dấu hiệu · Có dấu hiệu · Có dấu hiệu | 4 câu, 6,70 s · 41–68 s |
| Chiếc cúc áo | Khối 4–5 cảnh 1 Huy thấy cúc lỏng. Khối 2 cảnh 2 mất câu Huy muốn tự làm, thay bằng mẹ thông báo sắp cầm kim. Khối 5–8 khâu, đặt, hỏi nhưng hai câu hỏi thiếu kết nối. | Có dấu hiệu · Chưa rõ · Chưa rõ · Có dấu hiệu | 4 câu, 10,33 s · 55–89 s |
| Bát canh để phần | Cảnh 1 nhận ra phần để dành. Cảnh 2 khối 2–7 mẹ nhường, con chia lại, đặt và buông. Lời ở 3 và 5 còn kể lại việc. | Rõ · Rõ · Có dấu hiệu · Rõ | 2 câu, 3,87 s · 41–70 s |

Chỉ 2/30 câu diễn trước hành động và 7/12 câu thoại tự chọn còn nguyên văn. Hai lời khóa cùng một câu mẫu đưa tổng số câu thoại lên 10. Không tính độ dài câu bị bỏ hoặc diễn biến sau điểm dừng vào thời lượng. Cả ba bản đều ngắn.

### Đợt sáu trên 03b988b

[Triển khai](https://github.com/thomasMinh1995/firstframe-ai/actions/runs/49125884201) · [Ảnh điểm dừng](assets/staging-353/staging-final.png) · [GIF đọc ba lớp](assets/staging-353/staging-final.gif)

Khớp sáu trace, 177 quan sát, 68/68 lần gọi, 23 bản trung gian, 144.884 token, 0,0881032 USD tham khảo. Có 62 phản hồi thành công. Tiếp tục sáu lần sau 503, mỗi lần chờ 20 giây, không tạo lại dự án. Không gặp 400 hoặc 429. Billing tắt trước và sau khi chạy.

| Ca | Gọi / 503 | Quan sát | Tạo nháp (s) | Token vào / ra | USD tham khảo | Bước cần xem đầu tiên |
| --- | ---: | ---: | ---: | ---: | ---: | --- |
| Chiếc khóa kéo | 6 / 1 | 20 | 41,87 | 19.243 / 3.602 | 0,0147779 | Mục 6 chưa rõ câu hỏi chia tay. Hai dàn cảnh thô mất câu khóa, phục hồi đúng trước kiểm. Câu 4 cảnh 1 bị báo sai vì dấu tách rời. Phát lại NFC xác nhận lỗi so khớp. Chưa có bản áp dụng. |
| Chiếc cúc áo | 21 / 2 | 46 | 125,52 | 23.664 / 2.958 | 0,0144942 | Plan mục 5 đã thiếu việc Huy giữ vạt theo v1, chi tiết không có trong brief. Các lần gọi 2 và 7 gặp 503. Dựng lại bỏ lượt xưng hô mơ hồ của Huy, chỉ còn giọng mẹ. |
| Bát canh để phần | 21 / 0 | 39 | 90,51 | 24.274 / 3.122 | 0,0150872 | Không lệch mốc. Bản thô cảnh 1 câu 6 nhắc lại động tác nhấc ở câu 4. Không thấy đặt xuống ở giữa nên tính một lần. Cảnh 2 mẹ nhường, con mời lại và san canh trước khi buông. |
| Chậu húng qua ngưỡng cửa | 5 / 0 | 16 | 19,75 | 18.152 / 2.924 | 0,0127556 | Dàn cảnh cảnh 2 đưa quy tắc xưng hô vào hành động và gật trước đề nghị. Sau sửa thiếu lời xác nhận và động tác đặt. Bị chặn dù câu cuối đúng. |
| A | 7 / 1 | 23 | 48,18 | 19.769 / 4.950 | 0,0183057 | Plan đủ ba mốc. Dàn cảnh cảnh 1 câu 3 đồng ý quá sớm. Sau ghép còn lỗi thứ tự và thiếu thao tác thực ở cảnh 3. Bị chặn. |
| B | 8 / 2 | 33 | 67,40 | 19.492 / 2.734 | 0,0126826 | Plan giữ thứ tự. Cảnh 1 câu 2–3 đã lộ trở ngại trước lần thử ở câu 4, hai lần sửa không khắc phục. Bị chặn. |

Story Plan đạt 12 mốc và một chưa đủ căn cứ. Đề xuất có 13/13 điểm dừng nhưng còn sai ở phần dẫn tới mốc. Từ áp dụng qua Writer, bản chọn và PDF xác minh 4/13, còn 9 chưa kiểm. A/B có đủ 5/5 mốc trên plan và đề xuất, chưa có bản áp dụng. Liền mạch đạt một, trượt bốn, chưa xác minh một.

| Ca | Mở, chuyển biến và kết trên bản chọn | Mạch · Tương tác · Thoại · Kết | Lời · Đọc · Tổng ước tính |
| --- | --- | --- | --- |
| Chiếc cúc áo | Cảnh 1 khối 3–5 Huy giữ cúc rồi buông. Cảnh 2 khối 2, 5 và 7 đều là mẹ nói. Khâu ở 4, dặn ở 5, đặt ở 6 rồi hỏi có mang áo, thiếu lựa chọn của Huy. | Có dấu hiệu · Chưa rõ · Có dấu hiệu · Có dấu hiệu | 3 câu, 8,31 s · 56–92 s |
| Bát canh để phần | Một bát trống ở cảnh 1 khối 5 gợi phần để dành. Cảnh 2 khối 2–4 mẹ mời, đẩy bát rồi được mời lại. Khối 6–7 Vy chia và buông bát trước khi ăn. | Rõ · Rõ · Rõ · Rõ | 2 câu, 3,90 s · 57–94 s |

Hai bản PDF mỗi bản một trang, lần lượt 12 và 14 khối. Bản chọn giữ nguyên 21/54 câu diễn mới và 4/7 câu thoại tự chọn. Tính thêm một câu khóa. Cả hai bản đọc đều ngắn.

### Đợt bảy trên 7b1e6f7

[Triển khai](https://github.com/thomasMinh1995/firstframe-ai/actions/runs/49129204005) · [Ảnh điểm dừng](assets/staging-353/staging-404.png) · [GIF đọc ba lớp](assets/staging-353/staging-404.gif)

Đã kiểm SHA hai dịch vụ và trạng thái không gắn billing trước và sau. Khớp 73/73 yêu cầu trên bốn trace, 137 quan sát, 70/70 phản hồi có kết quả và chín bản trung gian. 98.244 token được báo, 0,0553540 USD tham khảo. Hai lỗi 503 được tiếp tục cùng bước sau 20 giây mỗi lần. Lần gửi cuối bị 429 và không thử lại.

| Ca | Gọi / 503 | Quan sát | Tạo nháp (s) | Token vào / ra | USD tham khảo | Bước cần xem đầu tiên |
| --- | ---: | ---: | ---: | ---: | ---: | --- |
| Chiếc khóa kéo | 24 / 1 | 45 | 120,74 | 26.089 / 3.634 | 0,0169117 | Plan mục 4 gộp hai lần kéo. Sau 503 ở lần 2, tiếp tục lập plan ở lần 3. Câu 8 cảnh 2 lần 5 thiếu câu khóa, được khôi phục trước khi kiểm. Writer lặp nhịp thở ở khối 4 cảnh 1. Đúng hai lần kéo và cả hai điểm dừng. |
| Chiếc cúc áo | 24 / 1 | 45 | 120,82 | 25.321 / 3.377 | 0,0160388 | Lần 1 gặp 503 khi làm rõ, tiếp tục ở 2. Mục 5 của plan đã thiếu việc Huy giữ vạt. Chấm trượt vì đáp án v1 yêu cầu, dù brief không nêu. Sau sửa câu 6 cảnh 2 còn lời dẫn ngay trước câu hỏi. |
| Bát canh để phần | 21 / 0 | 39 | 90,62 | 24.221 / 3.023 | 0,0148238 | Không trượt mốc bắt buộc. Bắt đầu lặp ở mục 5 của plan. Writer tả muôi đã trong tay ngay trước động tác cầm ở cảnh 2 khối 5. Đúng hai bát và đúng người chia, đặt, buông. |
| Chậu húng qua ngưỡng cửa | 4 / 0 | 8 | 13,64 | 10.849 / 1.730 | 0,0075797 | Story Plan mục 4–6 đủ hai điểm dừng. HTTP 429 ở lần 4 khi sinh dàn cảnh. Chưa đủ dữ liệu để kết luận bước này hoặc các bước sau sai mốc. |
| A và B | — | — | — | — | — | Chưa chạy. Không có dự án hoặc trace mới. |

**Kỹ thuật** · Hai PDF đầu mỗi tệp 16 khối và hai trang. Bát canh để phần có 14 khối trên một trang. Tên phim trong bản chọn là Bát Canh Đêm. Ba tệp khớp trọn 46 khối, gồm tên người nói, thứ tự và dấu câu. Thời lượng ở đầu PDF là mục tiêu lấy từ brief.

**Liền mạch** · Story Plan của bốn phim đạt 8/8 mốc. Xác minh 6/8, còn hai chưa có dữ liệu ở đề xuất, áp dụng, Writer, bản chọn và PDF. Chiếc khóa kéo và Bát canh để phần đạt. Chiếc cúc áo trượt ở hành động 2 cảnh 2. Chậu húng chưa xác minh được sau plan. Phát lại dàn cảnh cũ trên bộ kiểm mới vẫn chặn A/B, không tính vào đợt sinh mới.

| Ca | Mở, chuyển biến và kết trên bản chọn | Mạch · Tương tác · Thoại · Kết | Lời · Đọc · Tổng ước tính |
| --- | --- | --- | --- |
| Chiếc khóa kéo | Khối 2–6 cảnh 1 kéo hai lần rồi dừng. Cảnh 2 khối 2–3 ba đề nghị, Mai thả lỏng. Khối 6–8 họ cùng kéo rồi ba nhìn và hỏi ở 9–10. Tình huống dọn đi còn mờ. Trang 2 chỉ còn cái nhìn và câu hỏi. | Rõ · Rõ · Có dấu hiệu · Có dấu hiệu | 2 câu, 3,07 s · 52–90 s |
| Chiếc cúc áo | Cảnh 1 khối 3–4 thấy cúc lỏng rồi thả. Cảnh 2 khối 4–8 Huy muốn tự làm, mẹ vẫn khâu, Huy nửa trách. Đặt áo, dặn đi đường rồi hỏi ở 9–12. Trang 2 chỉ còn câu cuối. | Rõ · Có dấu hiệu · Rõ · Có dấu hiệu | 6 câu, 10,46 s · 66–107 s |
| Bát canh để phần | Khối 4 cảnh 1 có một bát trống. Khối 3–6 cảnh 2 mẹ nhường canh, con cảm ơn, chia rồi đặt phần của mẹ. Lời rủ ở 7 chen giữa đặt và buông ở 8. | Rõ · Rõ · Có dấu hiệu · Rõ | 3 câu, 5,64 s · 51–84 s |

**Chất lượng** · Cả ba bản có thể đọc được mở, thân và kết. Chưa bản nào đạt 120–180 giây. Giữ nguyên 35/84 câu diễn mới, 9/14 câu thoại tự chọn và hai câu khóa. Đánh giá của một lượt đọc, giọng Linh 190 từ/phút cho phần thoại, ước lượng khoảng thời gian theo từng khối hành động.

Phát lại ngoại tuyến đúng đầu ra lần 8 của hai phim đầu tái hiện các khối đã chọn. Chiếc cúc áo giữ 5/5 câu tự chọn. Chiếc khóa kéo chỉ giữ 1/5. [Bộ kiểm thoại](https://github.com/thomasMinh1995/firstframe-ai/blob/7b1e6f72f321e9f93b70603dd10c83ddf0604928/backend/app/application/scene_dialogue.py#L178-L218) loại lời đáp của Mai sau một động tác vì không nằm cùng vị trí với lời ba. Ba câu sau nhắc việc không khớp thao tác kế tiếp. Đây là khác biệt giữa đầu ra mô hình và bản dựng.

### Điều còn thiếu sau bảy đợt

- Đã kiểm bằng công cụ metric v1 cùng 40 phiếu và 40 trace trên bảy bản. 500 lần gọi, 1.235 quan sát, 441 phản hồi có kết quả, 58 lỗi 503 và một lỗi 429. Trong 40 lượt có 9 lượt liền mạch, 25 lượt xác định được lỗi và 6 lượt thiếu căn cứ. Lỗi đầu tiên có bằng chứng xuất hiện 17 lần ở dàn cảnh và 8 lần ở Story Plan. Cả 18 bản chọn có PDF đều ngắn.
- Ở cả sáu lượt Chiếc cúc áo có đủ Story Plan, v1 đòi Huy giữ vạt áo khi mẹ khâu nhưng brief chỉ nêu mẹ khâu. Giữ nguyên v1. Khi hiệu chỉnh tập kiểm, cần quyết định đây là ý tác giả bắt buộc hay một cách thể hiện sự phối hợp. Không đưa đáp án riêng vào prompt.
- Trước khi sửa thoại tiếp, kiểm một lượt đáp ngắn cách lời mở một cử chỉ, giữ đúng hai người và chặn câu kể việc chưa làm. Với thời lượng, phát triển lựa chọn và hệ quả trong phần thân rồi đọc diễn lại. Không cộng độ dài do lặp cử chỉ hoặc khoảng trắng trên PDF.
- Lỗi 429 xuất hiện lúc 22 giờ 56 ngày 13/12 giờ Việt Nam. Gemini báo chờ 57.816 giây, dự kiến tới 15 giờ ngày 14/12. Kiểm lại hạn mức trước khi chạy bổ sung ca 4, A và B bằng dự án mới trên cùng SHA. Giữ riêng ca 4 đã bị ngắt. Nếu SHA thay đổi, chạy đủ sáu ca thành đợt mới. Chỉ nghiệm thu khi đủ PDF, đúng thứ tự, đủ mốc và có căn cứ đọc diễn.

# Writer sau P0.1–P0.4 · Nghiệm thu #661

Nền [dev sau #656](https://github.com/thomasMinh1995/firstframe-ai/commit/6d6f3157b302416c2657e5f4a6a31752f7895167). Bản QA ghép [#662](https://github.com/thomasMinh1995/firstframe-ai/pull/662), [#663](https://github.com/thomasMinh1995/firstframe-ai/pull/663), [#664](https://github.com/thomasMinh1995/firstframe-ai/pull/664) và [#665](https://github.com/thomasMinh1995/firstframe-ai/pull/665). Cây Git của bốn bản sửa là `f4ab333bea831ce439cf081dbb10342001c63085`. Mã ứng dụng nạp trong tiến trình kiểm có SHA-256 `ed07e582688b3892f74e4ebf6788b027c063578e29c4effd6c50d0b781e21c0e`.

## Kết luận

Bản nối cảnh đạt **58/58 mốc bắt buộc, 13/13 điểm dừng** ở Writer và PDF. Cả sáu phim nằm trong khoảng 124–147 giây theo công thức của FirstFrame. Thời lượng diễn thực tế còn cần xác nhận. Có 12/13 cảnh trong khoảng phân bổ. Cảnh hai *Chiếc cúc áo* thiếu một giây, nhịp kết còn hai câu hỏi cạnh nhau. Ưu tiên giữ nguyên điểm cắt.

Không có bằng chứng đủ để quy kết thay đổi cho model. Cố định đầu vào cho thấy việc sửa bộ lọc giúp giữ lời đúng nhịp, nhưng riêng việc lọc lại không đưa phim cũ lên hai phút.

## Đã kiểm gì

- Áp dụng [metric v1](../../evaluations/screenplay-quality-rubric-v1/README.md). Đếm 13 mốc vào, 32 hành động và 13 điểm dừng. Từng mốc có khối và trích đoạn. Khi kiểm PDF còn có số trang. Ghi mức nội dung riêng cho từng trục, không cộng điểm để bù mốc trượt.
- Dùng sáu brief và dàn cảnh lưu ở [#655](https://github.com/thomasMinh1995/firstframe-ai/issues/655). So khớp hash của brief, giữ năm dàn cảnh. Ca B cần một ứng viên riêng. Tạo phần mở và trạng thái đầu theo quy tắc mới, tính lại phân bổ giây của hai cảnh. Xác minh bản cũ bị chặn trước Writer. Không ghi đè bản của tác giả.
- Bước lệch sớm nhất quan sát được ở ca B cũ là phần mở của Story Plan. Dàn cảnh thiếu hoạt động vào và Writer cũ giữ nguyên thiếu sót đó. Các lỗi khác ở cặp #656 xuất hiện khi ghép đề xuất diễn xuất hoặc thoại trước lọc, kể cả nhắc lại hành động và diễn tiếp sau điểm kết.
- Dùng Gemini Developer, `gemini-3.5-flash-lite`, môi trường trace `benchmark` trên VM staging. Kiểm project không gắn billing, không chuyển sang Vertex. Tiến trình kiểm có mã ghép riêng. Phép đo không thay đổi bản đang phục vụ. Chỉ gọi Writer. Không sinh lại Story Plan và dàn cảnh qua API, không duyệt thay người dùng, không sửa cảnh bằng góp ý tay.
- **Trước lọc** là bản dựng chẩn đoán từ hành động đã chốt, lời có sẵn, các đề xuất của mô hình ở đúng vị trí khai báo. JSON thô được đối chiếu riêng. **Sau lọc** là các khối Writer thực sự ghép. Cảnh sau trong phép thử nối nhận bản sau lọc của cảnh liền trước. Không có nhánh chính thức chạy toàn phim với bản trước lọc.
- Đọc bằng mã phiên bản, chấm theo dẫn chứng rồi kiểm lại bằng script. Một người đọc QA bằng Codex đã biết một phần kết quả khi gỡ lỗi. Chưa có hai phiếu độc lập. A/B đã tham gia tìm lỗi, chỉ dùng làm kiểm hồi quy.
- Xuất bằng `render_pdf` của ứng dụng từ từng bản sau lọc ở khu QA riêng, kiểm tiêu đề, thứ tự, vai thoại, từng câu và điểm kết với văn bản đọc ngược. Đây là phép thử từ đầu vào Writer đến PDF, chưa kiểm tạo mới trọn luồng qua giao diện staging.

## Phát lại và sinh mới

| Nguồn | Mốc đạt | Điểm dừng | Phim 120–180 giây | Giây ước tính theo thứ tự sáu ca |
| --- | ---: | ---: | ---: | --- |
| #656 trước lọc | 49/58 | 9/13 | 4/6 | 155 · 139 · 155 · 146 · 188 · 98 |
| #656 sau lọc | 57/58 | 13/13 | 0/6 | 53 · 53 · 57 · 46 · 87 · 42 |
| Phát lại đề xuất #656 trên bản sửa | 49/49 | 11/11 | 0/5 | 54 · 55 · 57 · 46 · 87 · chặn |
| Đề xuất mới, đầu vào cảnh cố định, trước lọc | 58/58 | 13/13 | 6/6 | 162 · 155 · 155 · 128 · 174 · 159 |
| Cùng đề xuất cố định, sau lọc | 58/58 | 13/13 | 6/6 | 155 · 147 · 145 · 128 · 153 · 130 |
| Nối cảnh trước lọc | 58/58 | 13/13 | 6/6 | 166 · 159 · 155 · 128 · 169 · 145 |
| Nối cảnh sau lọc | 58/58 | 13/13 | 6/6 | 146 · 127 · 131 · 124 · 147 · 126 |

1. **Cùng phản hồi #656.** 14/14 phản hồi có thể kiểm lại nghiêm ngặt, gồm 13 Flash-Lite và một Flash. Bản sửa xử lý lại 12, chặn hai ảnh chụp nguồn của B trước khi viết. Tính tổng cho năm phim Flash-Lite hoàn chỉnh. Hai phim pilot giữ thêm mỗi phim một lời hợp tác. Phép chuyển lời kể thành thoại sửa xưng hô ở một cảnh. Phát lại chỉ thay đổi ít giây. Phần lớn mức tăng đến từ việc sinh thêm phần diễn có thể giữ.
2. **Cố định trạng thái vào.** Mỗi cảnh nhận cùng trạng thái đã chuẩn bị sẵn. Dùng cùng 13 phản hồi trước và sau đổi bộ lọc. Khi thiếu phần diễn thật của cảnh trước, sáu phim còn 21 lượt lặp nguyên văn của cử chỉ phụ. Kết quả này giúp cô lập lỗi, không đại diện cho việc viết nối cảnh.
3. **Nối cảnh.** Chuyển nguyên khối đã viết của từng cảnh vào yêu cầu kế tiếp. Giữ nguyên 5 cảnh đầu khớp cả yêu cầu lẫn kết quả từ lượt cố định. Chỉ chạy những cảnh chịu ảnh hưởng khi đổi cách ghép. Bản đối chiếu cuối gồm các phản hồi của nhiều vòng, có 1 cảnh được gọi trực tiếp với bản sửa cuối. 12 phản hồi còn lại tái hiện nguyên vẹn trên bản này. Với cả 13 cảnh, đối chiếu lại đầu vào, prompt, schema, khối lưu, thời lượng và trace gốc. Không chọn theo điểm, không coi các lượt này là mẫu độc lập.
4. **Tách ảnh hưởng.** Trước lần sửa cuối về lời nhờ, hai ca có câu lệch nhịp dù đủ mốc. Trên cùng phản hồi đã lưu, chỉ hai lượt thoại phụ bị loại, mọi hành động giữ nguyên. Kiểm lại riêng các cảnh bị ảnh hưởng sau sửa thay vì chọn kết quả tốt nhất. Chênh lệch giữa hai lượt sinh khác nhau có cả biến động của mô hình.

## Đọc từng ca nối cảnh

| Phim | Mốc | Cắt | Giây sau lọc theo cảnh | Lượt thoại trước → sau | Giây nếu cử chỉ phụ chỉ 3 giây |
| --- | ---: | ---: | --- | ---: | ---: |
| Chiếc khóa kéo | 9/9 | 2/2 | 62 + 84 | 6 → 3 | 122 |
| Chiếc cúc áo | 9/9 | 2/2 | 68 + 59 | 6 → 6 | 109 |
| Bát canh để phần | 9/9 | 2/2 | 56 + 75 | 4 → 2 | 108 |
| Chậu húng qua ngưỡng cửa | 9/9 | 2/2 | 56 + 68 | 2 → 2 | 103 |
| Ca kiểm A | 13/13 | 3/3 | 49 + 58 + 40 | 4 → 2 | 130 |
| Ca kiểm B | 9/9 | 2/2 | 62 + 64 | 6 → 3 | 105 |

- *Chiếc khóa kéo* giữ đủ hai lần thử. Ở cảnh hai, lời nhận giữ nắp đi trước lúc ghì. Người cha gỡ vải, chà nến và kéo thử cùng con, đặt nến xuống rồi mới hỏi. Không có lời đáp. Trang hai chỉ còn lời kết và tên người nói.
- *Chiếc cúc áo* giữ đúng lần thả tay, người mẹ vào sau đó. Mẹ xác nhận khi con đang giữ áo. Câu hỏi về bữa sáng chưa có lời đáp làm yếu câu hỏi cuối. Một cử chỉ xuất hiện bốn lần trong cùng đề xuất, giữ một lần.
- *Bát canh để phần* mở bằng một bát trống. Sau lời mời, Vy chia phần và buông tay đúng lúc. Phần diễn vẫn thiên về ánh mắt.
- *Chậu húng qua ngưỡng cửa* giữ đoạn trao đổi trước khi nâng, đặt vững rồi buông. Dàn cảnh còn mô tả chung cách hai người phối hợp.
- Hai ca kín đạt 22/22 mốc và 5/5 điểm dừng. Bản sửa giữ đúng xưng hô khi chuyển lời kể thành thoại, chặn lời nhờ trao vật đã muộn và tránh lời xen giữa nguyên nhân với kết quả tức thời ở mốc âm thanh. Trong một cặp đầu vào giống nhau, hai lần sinh có nội dung đề xuất khác nhau, cùng cho khối kết sau lọc giống nhau.

| Mức “Rõ” theo v1 | Cố định trước → sau | Nối cảnh trước → sau |
| --- | ---: | ---: |
| Mở–thân–kết | 6 → 6 | 6 → 6 |
| Chuyển biến quan hệ | 6 → 6 | 6 → 6 |
| Lời thoại và khoảng lặng | 0 → 3 | 2 → 6 |
| Câu kết và nhịp | 2 → 5 | 1 → 5 |

Các ô đếm số phim trong sáu ca. “Rõ” đòi hỏi có chi tiết làm căn cứ. Trục này không đo độ phong phú của mọi cử chỉ. Sau lọc lượt nối giữ 18/28 lượt thoại kể cả lời chốt.

## Đọc thời lượng

FirstFrame tính bốn giây mỗi câu hành động, hai giây với kết quả tức thời thuộc điều kiện của `performed_seconds`, cộng thời lượng thoại theo 190 từ/phút rồi làm tròn từng cảnh. Giữ nguyên công thức khi so sánh. Không cộng khoảng nghỉ giả, không nhân đôi hành động để đạt ngưỡng. Đo thử giọng Linh cục bộ chỉ kiểm phần lời. Những cử chỉ xảy ra đồng thời có thể làm thời gian diễn ngắn hơn.

Có 124 cử chỉ phụ chiếm 496/801 giây ước tính, 60 câu chứa từ chỉ hướng nhìn. Không còn cử chỉ phụ lặp nguyên văn trong cùng phim. Còn lặp về ý. Nếu chỉ giảm cử chỉ phụ từ bốn xuống ba giây, chỉ 2/6 phim đạt. Nếu giảm xuống hai giây, còn 0/6. Đây là phân tích độ nhạy, không thay thước đo. Đọc thử tại bàn kèm thao tác thật trước khi cam kết thời lượng. Khi thiếu thời gian, cần phát triển sự phối hợp hoặc trở ngại có căn cứ ở phần thân, giữ nguyên câu chốt và không thêm cử chỉ vô nghĩa.

## Kiểm chứng Langfuse và giới hạn so sánh model

- Đọc lại bằng chứng #656 từ Langfuse. 47 lần gọi, 42 trace, 94 quan sát. Có 14 phản hồi hợp lệ, 28 lần HTTP 503, một lần HTTP 429, ba timeout và một phản hồi sai định dạng. Trace cũ thiếu hash dự án ở span Writer. Kiểm riêng với hash snapshot và dữ liệu của bước gọi mô hình.
- Toàn bộ pilot và các lần sửa Flash-Lite có 84 lần gọi, 63 trace, 168 quan sát. Có 61 phản hồi hợp lệ và 23 lần 503. Bốn lượt kiểm đầu thiếu hash dự án trong span Writer, có biên nhận và hash đầu vào riêng. Lượt cố định có 13 cảnh trong tám trace. Lượt nối cuối có 13 cảnh trong 13 trace với 26 quan sát, đủ hash dự án. Mọi khối sau lọc ở lượt nối khớp cả kết quả đã lưu và lần ghép lại trên bản cuối. Không cộng hai nhóm này vào 84 lần gọi một lần nữa.
- Đối chiếu đúng scene, release, model, trạng thái, input, prompt, schema, dữ liệu thô, dữ liệu đã parse, đầu ra Writer và giây mục tiêu. Mỗi lần gọi có cặp `writer` và `screenplay_generation`. Một trace có thể chứa nhiều cảnh. Trace chỉ chứa siêu dữ liệu. Hash mã ứng viên, biên nhận, nguồn và kết quả chấm có dẫn chứng ở hồ sơ QA riêng.
- Trong ngày 21/12, phần bổ sung Flash dừng khi trả 429 theo hạn mức ngày. Quota và các lượt bổ sung sau đó được tách riêng bên dưới.

## Kiểm hồi quy sau khi các PR vào dev

Năm PR P0 đã vào `dev` theo thứ tự [#662](https://github.com/thomasMinh1995/firstframe-ai/pull/662) (`e526b65`), [#663](https://github.com/thomasMinh1995/firstframe-ai/pull/663) (`25bc8d0`), [#664](https://github.com/thomasMinh1995/firstframe-ai/pull/664) (`d93c346`), [#665](https://github.com/thomasMinh1995/firstframe-ai/pull/665) (`53be3b4`) và [#666](https://github.com/thomasMinh1995/firstframe-ai/pull/666) (`9b25b10`). Từng PR có 4/4 kiểm tra đạt. Phát lại trên `5f2c3c0` và [bản dev `cca162f`](https://github.com/thomasMinh1995/firstframe-ai/actions/runs/51020301509) vẫn khớp 13 cảnh, 58 mốc, 13 điểm dừng, 801 giây ước tính và dẫn chứng trên sáu PDF. Đọc lại 13 trace qua VM xác nhận đủ 26 quan sát đã chọn. Đây là kiểm tra dữ liệu đã ghi.

- Đối chứng `gemini-3.8-flash` dùng mã, ảnh chụp đầu vào, prompt và schema từ #656 trong tiến trình QA tạm trên staging. Giới hạn chờ 180 giây. Gemini Developer không gắn billing. Không gửi lại các lượt chưa rõ kết quả sau timeout. Giữ riêng bản QA và release của VM khi so Langfuse.
- Ngày 22/12, 18 lượt có biên nhận khớp 18 trace mới. Có 12 lỗi 503, 3 lần hết thời gian chờ, 1 phản hồi sai định dạng và 2 JSON đúng schema. Một JSON đến được bản sau lọc. Một JSON bị Writer từ chối. Tách riêng một yêu cầu bị ngắt kết nối khi đổi bản, không có biên nhận hoặc quan sát. Gộp phản hồi cũ, 3/13 cảnh trả JSON hợp lệ, 2/13 cảnh có đủ hai lớp ở cả hai model. Trước lọc Flash đạt 9/9 và Flash-Lite 7/9 mốc trên hai cảnh đó. Sau lọc cả hai đạt 9/9, gồm 2/2 mốc dừng. Chưa có phim Flash đủ cảnh để xếp hạng.
- Ở cảnh hai *Chậu húng qua ngưỡng cửa*, Langfuse ghi bước sinh thành công và Writer thất bại. Phát lại cho thấy bộ kiểm xưng hô hiểu nhầm số “ba” trong câu đếm là cách gọi bố. Khi mất lời đề nghị, câu xác nhận không còn đúng thứ tự. Writer từ chối cảnh do thiếu trao đổi bắt buộc. Lỗi này xảy ra sau khi đọc JSON.
- Trước lọc đạt 5/5 mốc riêng cảnh hai. Trên #656 và khi phát lại qua P0 cũ không có bản sau lọc để chấm. Bản sửa giữ hai câu nguyên văn ở khối 2 và 3. Sau đó mới đưa chậu qua ngưỡng, đặt vững và cùng buông tay ở khối 6. Đạt 5/5, gồm mốc dừng. Phần đề nghị có hẹn đếm, chưa nghe nhịp đếm khi nhấc. Ước tính chỉ 25 giây, thiếu 42 giây so với mức tối thiểu phân bổ cho cảnh. Không cộng lần phát lại này vào sáu phim Flash-Lite.

## Chạy lại khi có hồ sơ QA riêng

Từ `backend`, nạp môi trường test cách ly, tắt dotenv và kết nối ra ngoài. Lệnh phát lại không cần khóa nhà cung cấp. Đặt các đường dẫn bên dưới tới cùng một biên nhận, snapshot và phần trace của đúng phiên bản. Chạy kiểm nghiêm ngặt trên bản gốc trước khi so bộ lọc trên bản ghép.

```sh
python -B -m pytest -q tests/test_writer_replay_comparison.py
python -B -m scripts.writer_filter_benchmark "$PROJECT" "$RECEIPT" --trace "$TRACE"
python -B -m scripts.writer_filter_benchmark "$PROJECT" "$RECEIPT" --trace "$TRACE" --recheck
```

Ở bản gốc dùng lệnh thứ hai. Ở bản ghép dùng lệnh thứ ba. `--recheck` giữ nguyên phản hồi, cho phép đổi chỉ dẫn và thêm trường gợi ý `rehearsal` khi phần đầu vào còn lại trùng hash. Mọi thay đổi này phải hiện trong báo cáo. Tách trạng thái `blocked_before_writer` khỏi lỗi gọi mô hình. `actor_echo` cho biết có bỏ một tiền tố tên người bị lặp trong cử chỉ, không ghi nhận là khớp nguyên văn. Nếu thay đổi hành động, nguồn, vai hoặc schema, dùng lượt sinh riêng và không so như cùng đầu vào.

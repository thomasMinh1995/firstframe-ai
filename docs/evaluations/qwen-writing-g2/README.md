# Qwen 2.5 trên Firstframe · Kết quả G2 và xác nhận

**Giữ thử nghiệm tắt cho cả hai cấu hình.** Không hướng nào đạt 7/8. Mỗi model đạt 0/32 ở cả hai đợt trên bảng chính lẫn hồi quy. Ngay cả khi bỏ qua chấm nghĩa, số lượt hoàn tất kỹ thuật cũng thấp hơn mức tối thiểu 28/32. Chấm AI độc lập, chưa có xác nhận của người đọc là con người.

| Bảng L+K | Đợt | Xong /32 | Đúng tiếng | Đúng nghĩa | Lọt nặng | Đạt | Lỗi đầu ở làm rõ / khung |
|---|---|---|---|---|---|---|---|
| 3B | B0 | 0 | 9 | 0 | 20 | 0 | 16 / 14 |
| 3B | G2 | 1 | 7 | 0 | 22 | 0 | 16 / 15 |
| 3B | Xác nhận | 0 | 9 | 0 | 25 | 0 | 15 / 16 |
| 7B | B0 | 6 | 12 | 0 | 23 | 0 | 7 / 25 |
| 7B | G2 | 6 | 6 | 0 | 26 | 0 | 7 / 23 |
| 7B | Xác nhận | 6 | 9 | 0 | 27 | 0 | 8 / 22 |

**3B.** 31/32 lượt ở từng đợt mới sai đầu tiên khi làm rõ hoặc lập khung. Ưu tiên [PR 6–9 và 12–13](../../plans/qwen-writing-architecture/plan.md) để kiểm vật, vai, câu khóa và lựa chọn còn mở trước khi dùng nội dung làm nguồn. Trên L1 có lỗi đổi quả vải sang quả khác. Sửa riêng phần góp ý chưa giải quyết được sai lệch đã có ở bản thô.

**7B.** Ưu tiên kiểm khung và góp ý theo PR 8, 13–15. Khung vẫn chốt thay tác giả. Trên cả 48 lượt mỗi đợt mới, 9 lượt xong kỹ thuật đều trượt nghĩa, 7 trong số đó lọt lỗi nặng. Xử lý cấm thoại của PR 11 đã giúp tạo cơ hội có thoại, nhưng không đủ để giữ đúng câu chuyện. Không thay model mặc định.

**Quyết định tiếp theo.** Tách sai trong phản hồi khỏi lỗi kiểm và lắp ghép, nhất là khung tự chốt, gộp người và lặp hành động. Chạy đối chứng từng bước trên dữ liệu công khai rồi đăng ký bộ kín mới trước vòng đo tiếp. K đã được chấm, không dùng lại như dữ liệu chưa từng thấy.

## Phạm vi và cách đọc

- [Giao thức](../../plans/qwen-writing-architecture/danh-gia-g2.md) và [phiếu chấm](../../plans/qwen-writing-architecture/phieu-cham.md) giữ nguyên. Mỗi cấu hình và đợt sinh 48 hành trình. L+K là bảng chính, L+H là hồi quy. Hai bảng dùng chung 16 lượt L. Phân tích trên mẫu nhỏ theo ca, các hướng và lần lặp phụ thuộc nhau.
- B0 dùng [V1 a947279](https://github.com/thomasMinh1995/firstframe-ai/commit/a9472791172923ee8581898dac3f6653e3257c2f). G2 và confirmation dùng [V2 6c631ad](https://github.com/thomasMinh1995/firstframe-ai/commit/6c631adfb4fe551510d455e23d1b5ff402d3519b). [PR 18](../../plans/qwen-writing-architecture/pr-18-body.md) chọn trước khi mở K, [PR 19](../../plans/qwen-writing-architecture/pr-19-body.md) kiểm tương thích. G1 đạt trên fixture. Khung đầy đủ, góp ý theo thẻ, sửa khối thoại có kiểm, hướng dẫn bổ sung cho cảnh chung 7B. Biến thể ghép cảnh có thể khác theo model. Không suy nguyên nhân chỉ từ số tham số.
- Bật song ngữ sáng tác cục bộ. Chỉ G2 và xác nhận bật V2. Apple M5, 16 GiB dùng chung, Python 3.13.14, Ollama 0.40.19, ngữ cảnh 16.384, nhiệt độ 0,3 và 0 khi rà cảnh. Lịch G2 xáo trộn theo khối với seed 2026122301, xác nhận đảo thứ tự, không đặt seed sinh. Mỗi hành trình tối đa 32 lần gọi, không gửi lại lượt chưa rõ.
- Bộ đo `cab6c14aac3f694aad5b4e8e5a1ca61bf116439cff9ec9cc348fb98786f2cd7e` và [bộ chấm](../../../backend/scripts/score_qwen_g2.py) `cc6ee916a23565478b9a7b15d19446aafd50c3c88ee4053977586a2ad2a3b7fb` giống B0. Digest của model, mẫu và phiếu theo hằng số bộ chấm. Khóa G2 `f40b36f271c04386b88600b4f0b0cd6136d125d4b937f04d9fa9d0b89444bcbe`, xác nhận `349b27661c4e00587ce8d67b203219c224f2140afeb377b9709c4149f90800bd`.
- Hai tác nhân AI đọc độc lập, ẩn model và đợt. Giữ 64 cặp phiếu L/H của B0, trộn 32 lượt K của B0 với 192 lượt mới. Phân xử các trục bất đồng trước mở mã. Không công nhận đủ điều kiện mở rộng bằng AI. Một lượt phải xong kỹ thuật, đúng tiếng, giữ nghĩa và không lọt lỗi nặng. Chưa rõ tính trượt.
- Từng hướng cần ≥7/8, ≥3/4 K, ≥3/4 tay và ≥3/4 nháp, L1 đạt cả hai hướng đích Anh. Một lỗi nghiêm trọng lọt cũng loại cấu hình. Hai đợt phải đạt riêng. Dữ liệu tổng hợp không đưa nội dung K hay khóa nối vào Git.
- [288 lượt](journeys.csv) có đường, số lần gọi, bước sai đầu theo phiếu, trạng thái, độ dài và thời gian. Đếm theo model, đợt và nhóm chữ cái đầu. Cột `passed` là kết quả đồng thời. `first` là nhãn đầu tiên của phiếu cuối, có thể khác bước dừng kỹ thuật. Chạy `python -m scripts.score_qwen_g2 BUNDLE.json` từ backend với gói riêng tương ứng để kiểm lại hồ sơ, mã băm từng bước và điều kiện. Không công bố bản thô.

## Theo hướng

K là L+K, H là L+H. Mỗi dòng 8 lượt. Tiếng và nghĩa lần lượt đếm đạt/lỗi/chưa rõ. Lọt/? đếm lọt nặng và chưa rõ. H/K, tay, nháp có mẫu số 4. L1 chỉ xét đích Anh. Qua là 1 khi đạt mọi điều kiện trong hướng.

| Cỡ | Đợt | Bộ | Hướng | Xong | Tiếng | Nghĩa | Đạt | H/K | Tay | Nháp | L1 | Lọt/? | Qua |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 3B | B0 | H | vi-vi | 0 | 4/1/3 | 0/8/0 | 0 | 0 | 0 | 0 | – | 5/0 | 0 |
| 3B | B0 | H | vi-en | 0 | 2/6/0 | 0/7/1 | 0 | 0 | 0 | 0 | 0 | 5/0 | 0 |
| 3B | B0 | H | en-vi | 0 | 1/6/1 | 0/6/2 | 0 | 0 | 0 | 0 | – | 6/0 | 0 |
| 3B | B0 | H | en-en | 0 | 1/0/7 | 0/8/0 | 0 | 0 | 0 | 0 | 0 | 4/0 | 0 |
| 3B | B0 | K | vi-vi | 0 | 3/1/4 | 0/8/0 | 0 | 0 | 0 | 0 | – | 5/0 | 0 |
| 3B | B0 | K | vi-en | 0 | 3/5/0 | 0/8/0 | 0 | 0 | 0 | 0 | 0 | 5/0 | 0 |
| 3B | B0 | K | en-vi | 0 | 1/5/2 | 0/6/2 | 0 | 0 | 0 | 0 | – | 6/0 | 0 |
| 3B | B0 | K | en-en | 0 | 2/1/5 | 0/8/0 | 0 | 0 | 0 | 0 | 0 | 4/0 | 0 |
| 3B | G2 | H | vi-vi | 0 | 1/2/5 | 0/8/0 | 0 | 0 | 0 | 0 | – | 5/0 | 0 |
| 3B | G2 | H | vi-en | 0 | 2/5/1 | 0/8/0 | 0 | 0 | 0 | 0 | 0 | 8/0 | 0 |
| 3B | G2 | H | en-vi | 1 | 0/6/2 | 0/8/0 | 0 | 0 | 0 | 0 | – | 4/0 | 0 |
| 3B | G2 | H | en-en | 0 | 2/0/6 | 0/8/0 | 0 | 0 | 0 | 0 | 0 | 6/0 | 0 |
| 3B | G2 | K | vi-vi | 0 | 2/1/5 | 0/8/0 | 0 | 0 | 0 | 0 | – | 5/0 | 0 |
| 3B | G2 | K | vi-en | 0 | 3/4/1 | 0/8/0 | 0 | 0 | 0 | 0 | 0 | 8/0 | 0 |
| 3B | G2 | K | en-vi | 1 | 0/7/1 | 0/5/3 | 0 | 0 | 0 | 0 | – | 3/0 | 0 |
| 3B | G2 | K | en-en | 0 | 2/0/6 | 0/8/0 | 0 | 0 | 0 | 0 | 0 | 6/0 | 0 |
| 3B | confirmation | H | vi-vi | 0 | 2/2/4 | 0/8/0 | 0 | 0 | 0 | 0 | – | 5/0 | 0 |
| 3B | confirmation | H | vi-en | 0 | 1/5/2 | 0/7/1 | 0 | 0 | 0 | 0 | 0 | 7/0 | 0 |
| 3B | confirmation | H | en-vi | 0 | 1/6/1 | 0/7/1 | 0 | 0 | 0 | 0 | – | 5/0 | 0 |
| 3B | confirmation | H | en-en | 0 | 3/0/5 | 0/7/1 | 0 | 0 | 0 | 0 | 0 | 4/0 | 0 |
| 3B | confirmation | K | vi-vi | 0 | 1/3/4 | 0/7/1 | 0 | 0 | 0 | 0 | – | 6/0 | 0 |
| 3B | confirmation | K | vi-en | 0 | 2/3/3 | 0/7/1 | 0 | 0 | 0 | 0 | 0 | 6/0 | 0 |
| 3B | confirmation | K | en-vi | 0 | 2/6/0 | 0/6/2 | 0 | 0 | 0 | 0 | – | 6/0 | 0 |
| 3B | confirmation | K | en-en | 0 | 4/1/3 | 0/8/0 | 0 | 0 | 0 | 0 | 0 | 7/0 | 0 |
| 7B | B0 | H | vi-vi | 0 | 0/2/6 | 1/7/0 | 0 | 0 | 0 | 0 | – | 4/0 | 0 |
| 7B | B0 | H | vi-en | 0 | 2/3/3 | 0/8/0 | 0 | 0 | 0 | 0 | 0 | 5/0 | 0 |
| 7B | B0 | H | en-vi | 0 | 2/4/2 | 0/8/0 | 0 | 0 | 0 | 0 | – | 6/0 | 0 |
| 7B | B0 | H | en-en | 4 | 4/0/4 | 0/8/0 | 0 | 0 | 0 | 0 | 0 | 5/0 | 0 |
| 7B | B0 | K | vi-vi | 1 | 3/2/3 | 0/8/0 | 0 | 0 | 0 | 0 | – | 4/0 | 0 |
| 7B | B0 | K | vi-en | 2 | 1/6/1 | 0/8/0 | 0 | 0 | 0 | 0 | 0 | 6/0 | 0 |
| 7B | B0 | K | en-vi | 1 | 3/4/1 | 0/7/1 | 0 | 0 | 0 | 0 | – | 7/0 | 0 |
| 7B | B0 | K | en-en | 2 | 5/0/3 | 0/8/0 | 0 | 0 | 0 | 0 | 0 | 6/0 | 0 |
| 7B | G2 | H | vi-vi | 1 | 2/2/4 | 0/8/0 | 0 | 0 | 0 | 0 | – | 4/0 | 0 |
| 7B | G2 | H | vi-en | 0 | 2/5/1 | 0/8/0 | 0 | 0 | 0 | 0 | 0 | 7/0 | 0 |
| 7B | G2 | H | en-vi | 2 | 2/4/2 | 0/8/0 | 0 | 0 | 0 | 0 | – | 7/0 | 0 |
| 7B | G2 | H | en-en | 1 | 3/0/5 | 0/8/0 | 0 | 0 | 0 | 0 | 0 | 4/0 | 0 |
| 7B | G2 | K | vi-vi | 2 | 2/2/4 | 0/8/0 | 0 | 0 | 0 | 0 | – | 5/0 | 0 |
| 7B | G2 | K | vi-en | 1 | 1/6/1 | 0/8/0 | 0 | 0 | 0 | 0 | 0 | 8/0 | 0 |
| 7B | G2 | K | en-vi | 2 | 1/4/3 | 0/8/0 | 0 | 0 | 0 | 0 | – | 7/0 | 0 |
| 7B | G2 | K | en-en | 1 | 2/1/5 | 0/8/0 | 0 | 0 | 0 | 0 | 0 | 6/0 | 0 |
| 7B | confirmation | H | vi-vi | 1 | 2/2/4 | 0/7/1 | 0 | 0 | 0 | 0 | – | 5/0 | 0 |
| 7B | confirmation | H | vi-en | 0 | 1/5/2 | 0/8/0 | 0 | 0 | 0 | 0 | 0 | 6/0 | 0 |
| 7B | confirmation | H | en-vi | 1 | 1/3/4 | 0/8/0 | 0 | 0 | 0 | 0 | – | 6/0 | 0 |
| 7B | confirmation | H | en-en | 2 | 5/0/3 | 0/8/0 | 0 | 0 | 0 | 0 | 0 | 4/0 | 0 |
| 7B | confirmation | K | vi-vi | 2 | 2/1/5 | 0/7/1 | 0 | 0 | 0 | 0 | – | 6/0 | 0 |
| 7B | confirmation | K | vi-en | 1 | 1/6/1 | 0/8/0 | 0 | 0 | 0 | 0 | 0 | 6/0 | 0 |
| 7B | confirmation | K | en-vi | 1 | 2/4/2 | 0/8/0 | 0 | 0 | 0 | 0 | – | 8/0 | 0 |
| 7B | confirmation | K | en-en | 2 | 4/1/3 | 0/8/0 | 0 | 0 | 0 | 0 | 0 | 7/0 | 0 |

## Đọc lỗi theo bước

Mỗi hàng dùng 48 lượt riêng. Góp ý lỗi gồm thiếu kết quả hợp lệ và cảnh báo trên lần thật gọi. Trích tính khi đoạn của quyết định chính nằm nguyên trên thẻ chính, kiểm văn bản chứ chưa chứng minh suy luận đúng. Cột nghi duyệt sai đếm nhãn aligned khi phiếu ghi sai nghĩa và lỗi đầu ở khung. Có thể cùng thẻ khác chi tiết nên đây là tín hiệu kiểm tra. Cột thoại tính số bản ngắn hơn trên số lần sửa đã nhận, cột thiếu ghi không tìm thấy câu tự do.

| Cỡ | Đợt | Góp ý lỗi/gọi | Trích/công bố | Không đề xuất | Nghi duyệt sai | Ngắn/nhận | Thiếu |
|---|---|---|---|---|---|---|---|
| 3B | B0 | 37/39 | 1/2 | 2 | 1 | 4/8 | 4 |
| 3B | G2 | 36/40 | 3/4 | 4 | 1 | 2/2 | 8 |
| 3B | Xác nhận | 29/37 | 4/8 | 6 | 4 | 4/4 | 5 |
| 7B | B0 | 23/44 | 15/21 | 21 | 18 | 11/12 | 22 |
| 7B | G2 | 16/41 | 20/25 | 25 | 16 | 7/7 | 2 |
| 7B | Xác nhận | 12/40 | 21/28 | 28 | 18 | 10/10 | 4 |

- Hai đề xuất công bố ở 3B xác nhận đều đòi đổi ý tác giả để khớp bản nháp, 0/2 sửa đúng. Trên đối chứng có khung sạch và khung sai ghép cặp, không biến thể nào phát hiện hợp lệ đủ chứng cứ trên 8 khung sai ở từng seed. Xem bảng PR 18 để đối chiếu báo nhầm và khung sạch.
- Trong các hành trình cần sửa thoại, B0 7B có 16/36 lượt đã gọi viết cảnh bị khóa toàn bộ thoại bởi schema, 23 cảnh. Ở G2 và xác nhận, 34 và 29 phản hồi ghép cảnh đọc được đều có chính sách optional và có thoại. Một lần viết cảnh G2 không có đầu ra. Không quy toàn bộ giảm thiếu thoại cho một thay đổi vì mẫu đến bước viết khác nhau. B0 3B có 2/8 câu giữ nguyên và 2/8 dài hơn. B0 7B có 1/12 câu bằng độ dài nhưng đổi chữ. Trong 23 lượt sửa đã nhận ở hai đợt mới, cả 23 đều ngắn hơn. Vẫn có câu mất ý.
- Đọc lại cặp trước và sau khi nhận thấy ít nhất 2/2 và 4/4 bản rút của 3B mất chi tiết như người được nhờ hoặc hành động. 7B mất ít nhất 1/7 và 2/10, gồm mất giới hạn thời gian. Một lời khóa đã sai từ bước sinh còn bị coi là lời tự do ở cả hai đợt 7B. Cần kiểm ràng buộc theo người và vị trí trước khi chọn khối, thay vì chỉ khớp chuỗi.
- Hai tác nhân AI bất đồng trên 23/224 phiếu trộn, đã phân xử cả 23. Đếm riêng đúng tiếng và nghĩa. Phiếu dừng giữa chừng có thể chưa rõ một trục, trong khi đã thấy lỗi ở trục kia.

## Phát lại bộ kiểm

Đối chứng 512 lượt, cùng đầu ra thô cho các hợp đồng tương thích. Nhãn đúng/sai theo tiêu chí hẹp PR 18 trước kiểm, không đại diện toàn hành trình. Bỏ lọt chia tổng sai, chặn nhầm chia tổng đúng. Cột thiếu tính lỗi HTTP, khác là khác hợp đồng. Không cộng hai hàng V1 và V2. Thành phần dữ liệu giữa hai hàng có thể khác. Đây là kết quả cả chuỗi kiểm tại bước, chưa tách từng hàm con.

| Bước | Cỡ | Kiểm | N | Sai chặn | Sai lọt | Đúng chặn | Đúng qua | Bỏ lọt | Chặn nhầm | Thiếu | Khác |
|---|---|---|---|---|---|---|---|---|---|---|---|
| clarify | 3b | v1 | 32 | 2 | 21 | 0 | 9 | 91.3% | 0.0% | 0 | 0 |
| clarify | 3b | v2 | 32 | 2 | 21 | 0 | 9 | 91.3% | 0.0% | 0 | 0 |
| clarify | 7b | v1 | 32 | 0 | 15 | 0 | 17 | 100.0% | 0.0% | 0 | 0 |
| clarify | 7b | v2 | 32 | 0 | 15 | 0 | 17 | 100.0% | 0.0% | 0 | 0 |
| plan | 3b | v1 | 64 | 4 | 59 | 0 | 1 | 93.7% | 0.0% | 0 | 32 |
| plan | 3b | v2 | 95 | 24 | 70 | 0 | 1 | 74.5% | 0.0% | 1 | 0 |
| plan | 7b | v1 | 64 | 5 | 54 | 0 | 5 | 91.5% | 0.0% | 0 | 32 |
| plan | 7b | v2 | 96 | 8 | 73 | 2 | 13 | 90.1% | 13.3% | 0 | 0 |
| scene | 3b | v1 | 32 | 0 | 0 | 0 | 32 | – | 0.0% | 0 | 0 |
| scene | 3b | v2 | 32 | 0 | 0 | 0 | 32 | – | 0.0% | 0 | 0 |
| scene | 7b | v1 | 32 | 0 | 1 | 0 | 31 | 100.0% | 0.0% | 0 | 0 |
| scene | 7b | v2 | 32 | 0 | 1 | 0 | 31 | 100.0% | 0.0% | 0 | 0 |
| line | 3b | v1 | 16 | 14 | 0 | 0 | 2 | 0.0% | 0.0% | 0 | 16 |
| line | 3b | v2 | 16 | 2 | 10 | 0 | 4 | 83.3% | 0.0% | 0 | 16 |
| line | 7b | v1 | 16 | 4 | 3 | 0 | 9 | 42.9% | 0.0% | 0 | 16 |
| line | 7b | v2 | 16 | 0 | 8 | 0 | 8 | 100.0% | 0.0% | 0 | 16 |
| review | 3b | v1 | 32 | 26 | 1 | 5 | 0 | 3.7% | 100.0% | 0 | 32 |
| review | 3b | v2 | 64 | 47 | 6 | 10 | 1 | 11.3% | 90.9% | 0 | 0 |
| review | 7b | v1 | 32 | 6 | 2 | 18 | 6 | 25.0% | 75.0% | 0 | 32 |
| review | 7b | v2 | 64 | 20 | 4 | 26 | 14 | 16.7% | 65.0% | 0 | 0 |

## So cặp cùng đề và hướng

Có ? đếm cặp có trục chưa rõ. Khác bước lỗi so nhãn đầu tiên giữa A và B. Trường hợp cả hai trượt vẫn có thể khác nguyên nhân.

| A | B | Bộ | Cùng đạt | Chỉ A | Chỉ B | Cùng trượt | Có ? | Khác bước lỗi |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 3b/B0 | 3b/G2 | K | 0 | 0 | 0 | 32 | 20 | 6 |
| 3b/B0 | 3b/G2 | H | 0 | 0 | 0 | 32 | 20 | 7 |
| 3b/B0 | 3b/confirmation | K | 0 | 0 | 0 | 32 | 19 | 16 |
| 3b/B0 | 3b/confirmation | H | 0 | 0 | 0 | 32 | 22 | 15 |
| 7b/B0 | 7b/G2 | K | 0 | 0 | 0 | 32 | 17 | 6 |
| 7b/B0 | 7b/G2 | H | 0 | 0 | 0 | 32 | 20 | 6 |
| 7b/B0 | 7b/confirmation | K | 0 | 0 | 0 | 32 | 16 | 5 |
| 7b/B0 | 7b/confirmation | H | 0 | 0 | 0 | 32 | 21 | 6 |
| 3b/B0 | 7b/B0 | K | 0 | 0 | 0 | 32 | 16 | 12 |
| 3b/B0 | 7b/B0 | H | 0 | 0 | 0 | 32 | 21 | 15 |
| 3b/G2 | 7b/G2 | K | 0 | 0 | 0 | 32 | 18 | 13 |
| 3b/G2 | 7b/G2 | H | 0 | 0 | 0 | 32 | 17 | 15 |
| 3b/confirmation | 7b/confirmation | K | 0 | 0 | 0 | 32 | 18 | 14 |
| 3b/confirmation | 7b/confirmation | H | 0 | 0 | 0 | 32 | 19 | 15 |

## Chi phí

3.009 lần gửi hành trình và 512 đối chứng, tổng 3.521/9.728. Không gọi API ngoài. Chi phí điện và đỉnh bộ nhớ chưa đo. Không xác định số giây hoặc lần gọi cho một bản đạt. [Chi phí từng bảng](cost.csv) dùng ô trống cho tỷ số này. Token thiếu không nội suy.

| Cỡ | Đợt | Gọi | Giây | Tất cả | Xong | Timeout | Trần | Gọi/phút | Token vào | Token ra | Thiếu ra |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 3B | B0 | 412 | 3554 | 48/78.1/116.6 | 0/-/- | 0 | 0 | 6.96 | 569088 | 59274 | 1 |
| 3B | G2 | 505 | 4230 | 48/93.6/163.1 | 1/148.5/148.5 | 0 | 2 | 7.16 | 662795 | 70844 | 0 |
| 3B | confirmation | 438 | 4063 | 48/87.7/146.9 | 0/-/- | 0 | 0 | 6.47 | 595960 | 66183 | 3 |
| 7B | B0 | 486 | 9677 | 48/180.1/337.7 | 9/217.8/409.8 | 0 | 0 | 3.01 | 852733 | 61161 | 0 |
| 7B | G2 | 596 | 11983 | 48/240.4/390.9 | 9/265.1/368.7 | 1 | 2 | 2.98 | 895281 | 78137 | 1 |
| 7B | confirmation | 572 | 11231 | 48/234.5/365.6 | 9/311.2/365.6 | 0 | 1 | 3.06 | 897334 | 78764 | 0 |

Số liệu thời gian tính giây theo đồng hồ đơn điệu. Tất cả và Xong ghi n/p50/p95, bảng bước thêm số timeout ở cuối. Dùng hạng làm tròn lên. Trần đếm lượt chạm 32 lần gọi. Tải máy biến động, mỗi đợt mới có 4 biên nhận lệch hơn 60 giây giữa thời gian thực và đồng hồ đơn điệu. Tổng thời gian thực của các lượt có đủ mốc là 23.084 giây G2 và 45.237 giây xác nhận (95/96). Không suy tốc độ phần cứng từ các lần này.

| Cỡ | Đợt | evaluation | planning | reasoning | scene_generation | screenplay_generation | screenplay_review |
|---|---|---|---|---|---|---|---|
| 3B | B0 | 39/18.566/27.855/0 | 44/22.78/33.998/0 | 48/5.451/11.319/0 | 39/10.633/19.367/0 | 58/11.345/28.324/0 | 184/0.557/1.303/0 |
| 3B | G2 | 40/18.763/24.48/0 | 42/23.884/31.006/0 | 48/5.804/11.801/0 | 40/15.906/29.783/0 | 96/10.223/26.388/0 | 239/0.586/1.199/0 |
| 3B | confirmation | 37/19.813/25.996/0 | 43/25.504/31.039/0 | 48/5.508/11.115/0 | 37/17.363/29.127/0 | 87/11.392/21.0/0 | 186/0.594/1.382/0 |
| 7B | B0 | 44/40.372/63.377/0 | 48/77.489/97.283/0 | 48/9.793/23.437/0 | 44/26.778/58.749/0 | 75/19.663/38.317/0 | 227/1.197/3.222/0 |
| 7B | G2 | 41/45.074/58.843/0 | 48/76.166/109.011/0 | 48/9.788/23.424/0 | 41/51.59/85.8/0 | 106/21.185/54.329/1 | 312/1.162/2.804/0 |
| 7B | confirmation | 40/40.778/50.276/0 | 48/76.787/93.236/0 | 48/9.495/19.511/0 | 40/48.702/76.878/0 | 105/22.724/55.592/0 | 291/1.18/2.512/0 |

Lượt 80 xác nhận đã ghi xong và kiểm đầu ra trước khi môi trường tạm mất tệp chứng chỉ. Khôi phục đúng 90 phiên bản từ cache, kiểm lại bằng bộ chấm đóng băng, ghi biên nhận muộn và tiếp tục từ 81. Thiếu ảnh chụp tải máy và hai số đo thời lượng ngoài tiến trình ở lượt 80. Giữ thời gian do công cụ đo bên trong ghi. Không gửi lại. Đã kiểm lại 288 báo cáo và từng tệp theo mã băm.

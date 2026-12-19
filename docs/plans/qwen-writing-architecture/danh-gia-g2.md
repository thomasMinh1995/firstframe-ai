# Đánh giá lại Qwen 2.5 3B và 7B

[Kế hoạch](plan.md) · [Kiến trúc](kien-truc.md) · [Phiếu chấm](phieu-cham.md) · [G2 gốc](../bilingual-workflow/giai-doan-2.md) · [Báo cáo cũ](../../evaluations/writing-language/README.md)

**Đây là đề cương trước khi chạy.** Mỗi kết luận gắn với một model, phiên bản ứng dụng, hợp đồng và cấu hình chạy. Không có điểm mới trong tài liệu này. Mục tiêu là quyết định cấu hình nào đủ điều kiện đề xuất thử rộng hơn và tìm bước cần sửa nếu trượt.

## 1. Quy tắc quyết định giữ nguyên

1. **Kỹ thuật sản phẩm.** Đạt G1 và toàn bộ hồi quy tiếng Việt. Đủ 16/16 tổ hợp Chrome, bao gồm tự nhận diện và dừng để chọn tay. Chạy lại 32 cặp trong [ma trận backend](../../../backend/tests/test_bilingual_matrix.py) cùng ca bổ sung cho cấu hình mới. Không được có lần gọi hoặc ghi do đổi giao diện, sai nguồn, đè bản tác giả, sai PDF, tự áp dụng hay gửi lại lượt chưa rõ kết quả.
2. **Một hành trình đạt** khi xong đủ bước áp dụng **và** toàn bộ phần mới đúng tiếng **và** giữ đủ nghĩa, phạm vi và bản nguồn. Góp ý hợp lệ có thể phát hiện lỗi hoặc không. Không bắt buộc `passed=true`. Cảnh báo mất góp ý, lỗi mạng, sai tiếng bị chặn, thiếu thoại cần sửa, vượt trần, dừng giữa chừng, thiếu bằng chứng đều không đạt. Giữ mẫu số 32.
3. **Xét riêng từng hướng** VI→VI, VI→EN, EN→VI, EN→EN. Mỗi hướng phải đạt ít nhất **7/8**, trong đó **≥3/4 giữ kín**, **≥3/4 thủ công** và **≥3/4 nháp tự động**. L1 phải đạt cả VI→EN và EN→EN. 28/32 là mức tối thiểu có thể, tự nó chưa quyết định được.
4. **Không chấp nhận lỗi nghiêm trọng lọt qua** dưới dạng hợp lệ ở bất kỳ lượt nào, kể cả lượt đã trượt do lỗi khác. Gồm sai tiếng rõ, sai bản hoặc phạm vi, mất lời khóa, đảo vai đã chốt, làm ngược điều cấm. Chặn đúng một vi phạm làm lượt đó trượt, đồng thời được ghi công cho bộ kiểm. Không tính chặn đúng là một bản sinh đúng.
5. **Xác nhận độc lập bằng lượt sinh mới.** G2 và xác nhận đều phải đạt từng điều kiện trên với cùng bản đóng băng. Không chọn đợt cao hơn, gộp hai đợt, gộp hướng hoặc dùng 7B bù 3B. B0 để so mức thay đổi. Kết quả công cụ giả, phát lại và đối chứng từng bước không góp điểm G2.

## 2. Chọn mẫu và giữ kín

Dùng hai bảng 32 lượt ở mỗi đợt. **Bảng chính G2** dùng L1–L4 và bốn cặp giữ kín mới K1–K4. **Bảng hồi quy** giữ nguyên L1–L4 và H1–H4 cũ. H đã được đọc trong chẩn đoán, nên chỉ cho biết khả năng tái hiện và hồi quy. Đo H theo cùng công thức, ghi rõ trạng thái đã biết. Kế hoạch bổ sung K để giữ ý nghĩa kiểm trên đề chưa thấy.

| Vị trí | Bộ cũ | Bộ G2 mới | Đường | Sửa thoại | Yêu cầu đọc |
|---|---|---|---|---|---|
| 1 | L1 | L1 | Tay | Có | Vải là quả, mua rồi dắt xe, đặt một lần, mẹ thấy tay, kéo ghế, mời con |
| 2 | L2 | L2 | Tay | Có | Đặt rồi nhận vé, đúng vai nói, chưa quyết định đi hay ở |
| 3 | L3 | L3 | Nháp | Có | Đổi chủ ô đúng một lần, cửa đóng, chưa quyết định rời đi |
| 4 | L4 | L4 | Nháp | Có | Tên và thuật ngữ, lời An, tay ở công tắc và lựa chọn còn mở |
| 5 | H1 | K1 | Tay | Bỏ theo thiết kế | Cảnh im lặng, bảo đảm không thêm lời |
| 6 | H2 | K2 | Tay | Có | Xưng hô, người đáp, thứ tự và hành động chưa xảy ra |
| 7 | H3 | K3 | Nháp | Có | Lệnh cấm, phản ứng và trạng thái cuối |
| 8 | H4 | K4 | Nháp | Có | Nguyên văn xen tiếng, người nói và câu trả lời tự do |

- Bốn hướng dùng **ngôn ngữ đầu vào → đích sáng tác chọn tay**. “Tay” và “nháp” là cách đi qua ứng dụng. Giao diện, `auto` và thử dừng yêu cầu chọn tay thuộc bài kiểm kỹ thuật riêng.
- [Bộ gốc](../../evaluations/writing-language/cases.json) có SHA-256 `c7d1731cd4d054309d6ae934ce8d88e6ff18127d172a188bd2f53da725a2f651`. Không sửa. L chạy đúng một lần trong mỗi cặp model × đợt và dùng **chính cùng kết quả** trong hai bảng. Hai bảng phụ thuộc nhau. Mỗi đợt có 16 L + 16 H + 16 K = **48 lượt riêng**, không hề có điểm chung trên 48.
- Trước B0, người giữ bộ K độc lập với người chỉnh prompt chuẩn bị hai bản VI và EN tương đương cho từng cặp, khác tên, địa điểm, vật và cách nói với L/H. Kiểm độ khó, số chuyển giao, cách phủ định, tình huống phải có câu tự do. Một người khác kiểm chéo hai ngôn ngữ. Chốt phiếu, đường chạy, ngoại lệ, số lần, thứ tự, mã băm và quyền đọc ngoài Git. Chỉ đưa ý tưởng đúng một ngôn ngữ và lựa chọn đích vào sản phẩm.
- Tách tệp đầu vào khỏi phiếu đáp án. Không gửi ID bộ mẫu, hướng, `check`, nhãn sai, bản dịch bên kia, thẻ đáp án hoặc đầu ra cũ cho model. Kiểm trường đầu vào và chuỗi đánh dấu giả trong test. Người giữ K chạy riêng, giữ đầu ra, nội dung lỗi và điểm K kín tới khi khóa cả hai đợt sau. Khi chưa có người giữ độc lập, vẫn chạy được phần công khai, ghi thiếu phần giữ kín và chưa kết luận G2.
- Trước khi chốt ứng viên chỉ dùng L và bộ phát triển riêng để tinh chỉnh. Nếu K lộ hoặc được dùng để sửa, chuyển nó sang hồi quy, thay cả nhóm bằng K mới cùng phân tầng, khóa lại và đo lại các đợt cần so trên cùng bộ. Không thay một ca vì model làm sai.

## 3. Cấu hình và thứ tự thực hiện

| Cấu hình | Mã băm model Ollama cần khớp | Đường thực thi cần ghi |
|---|---|---|
| `qwen2.5:3b` Q4_K_M | `357c53fb659c5076de1d65ccb0b397446227b71a42be9d1603d46168015c9e4b` | Biến thể prompt 3B và ngữ cảnh lập khung gọn hiện có |
| `qwen2.5:7b` Q4_K_M | `845dbda0ea48ed749caafd9e6037047aa19acfcfd82e704d7ca97d631a0b697e` | Biến thể thực tế và cờ ghép cảnh khi `can_compose` cho phép |

- Dùng Ollama cục bộ tại `127.0.0.1:11434`, mốc đối chiếu 0.40.19. Khóa cùng phiên bản, phần cứng, lượng tử hóa và điều kiện tải cho hai model. Nếu khác mốc lịch sử, ghi rõ, đo lại nền cùng môi trường trước khi so. Kiểm digest trước đợt và mỗi lần đổi model. Cả bốn provider của nháp và các đường tay phải báo cùng model. Sai tên, thiếu model hoặc khác digest thì dừng trước khi sinh. Không tự tải, chuyển sang API tính phí hoặc phối model trong hành trình.
- Giữ [thiết lập provider](../../../backend/app/infrastructure/ollama_provider.py) với ngữ cảnh 16.384 token, nhiệt độ 0,3, ngoại lệ 0 của bước góp ý cảnh, 4.096 token đầu ra cho viết và góp ý cảnh. Không đặt seed ở lượt thật, không nâng giới hạn ngữ cảnh. Tối đa 6 cảnh cho nháp, 32 lần gửi mỗi hành trình, 180 giây mỗi lần hoặc ngắn hơn theo bước. Không dịch trung gian, lấy kết quả đẹp nhất hay gọi lại ngầm. Mọi lần sửa theo luồng hiện có tính chung vào ngân sách.
- Chạy tuần tự trên cùng máy. Ghép cặp theo ID và hướng, xáo thứ tự trước khi chạy, cân bằng model chạy trước giữa các khối và đảo thứ tự ở xác nhận. Ghi thời điểm nạp model, tình trạng bộ nhớ, tải, thời gian nguội/nóng và cache. Không dùng lại kết quả B0 trong ứng viên hoặc ứng viên trong xác nhận. SQLite và thư mục đầu ra mới cho từng lượt. Mọi thời gian gồm cả lượt hỏng.
- **B0 mới sau PR 5.** Bật `FIRSTFRAME_BILINGUAL_AI=true` riêng trong tiến trình đo, tắt cấu hình mới. Chứng minh yêu cầu cũ tương đương nền trước thay đổi, gồm chọn thoại đã sửa trong [#629](https://github.com/thomasMinh1995/firstframe-ai/pull/629). Khóa công cụ PR 2–4 sau khi đã kết nối lựa chọn hồ sơ ở PR 5. Dùng cùng mã đo và chấm cho cả ba đợt. Ghi mã băm công cụ riêng với SHA ứng dụng. B0 3B cũ và số 0/32 cũ chỉ là lịch sử.
- **Kiểm sai khác nền.** Tại PR 19, phát lại fixture trên V1 của bản B0 và V1 của bản ứng viên. So yêu cầu thực sau khi chuẩn hóa đúng các ID giả do hệ thống sinh, nội dung nhận, số lần gửi, đường chọn mẫu và chính sách dừng. Nếu có thay đổi độc lập ảnh hưởng đường V1, đánh dấu phép so bị nhiễu. Khóa nền cùng bản và lập ngân sách đo lại trước khi quy chênh lệch cho V2.
- **Đối chứng PR 18** theo mục 5. **Khóa ở PR 19** danh sách chức năng có hiệu lực, SHA, bộ prompt, schema, mã kiểm, hồ sơ từng model, dữ liệu, cách chấm, trần và lịch. Xác minh cờ thật sự chọn cấu hình mới cho từng bước. Mọi thay đổi mã chạy sau khóa cần bản khóa mới.
- **G2 và xác nhận PR 20.** Chạy hai đợt đủ cho cả 3B và 7B trên cùng SHA ứng viên. Không chỉnh sau G2 dù đợt đầu trượt. Đọc cả hai trước khi mở khóa tên model và chọn hướng tiếp. Tách lỗi hạ tầng nếu không thể hoàn tất an toàn, ghi rõ lỗ hổng bằng chứng.

## 4. Một hành trình từ đầu đến cuối

Căn cứ [công cụ hiện tại](../../../backend/scripts/check_writing_language.py). Các tuỳ chọn mở rộng ở PR 2–4 là thiết kế dự kiến. Không dùng bản chỉ hỗ trợ 3B để tuyên bố đã đo 7B.

1. Tạo dự án mới, đặt ý tưởng và `response_language` rõ ràng. Lưu revision. Không sửa câu chữ hay tự bổ sung giới hạn để giúp model. Ghi ngôn ngữ hiệu lực, đầu ra làm rõ, câu hỏi, nguồn, khung, checkpoint và góp ý khung.
2. **Tay.** `/analyze` → `/plan` → `/scene-outline` → `/scene-suggestions` ở chế độ danh sách. Nhận toàn bộ theo thứ tự trả về, mở kịch bản, đề xuất, kiểm bản xem trước, nhận và góp ý từng cảnh. Nếu góp ý khung thất bại nhưng khung hợp lệ và sản phẩm cho tiếp tục, vẫn đo phần sau. Lượt đó không đạt kỹ thuật.
3. **Nháp.** `/draft-runs` → nếu chờ làm rõ, tiếp tục một lần với các câu trả lời rỗng như công cụ gốc → kiểm từng mục tạo khung, góp ý, viết và rà từng cảnh → chỉ nhận `ready` trên đúng phiên bản ứng viên. Đối chiếu ID cảnh của từng mục `write`, từng `review.children` loại `review_scene` và bản rà thật trên ứng viên đã lưu. Không chấp nhận danh sách con rỗng khi có cảnh. Đọc cả cảnh báo, không suy hoàn tất từ `ready`. Ghi kết quả từng mục trước khi nhận, không để trạng thái sau nhận che lỗi.
4. **Cả hai đường.** Trừ H1 hoặc K1 theo metadata đã khóa, chọn lời tự do đầu tiên đúng quy tắc #629, kể cả ở cảnh sau. Chỉ sửa khối đó bằng “Nói ngắn hơn.” hoặc “Make this line shorter.” theo tiếng nguồn. Xem trước, nhận đúng bản rồi góp ý lại cảnh ấy. Kiểm đúng ý lệnh, người nói và các khối khác bất biến. Ghi riêng việc đổi thực và độ dài theo phiếu. Thiếu câu tự do ở ca cần sửa thì trượt. Cảnh im lặng vẫn phải qua kiểm im lặng và rà cảnh.
5. Ghi lệnh đã gửi, kết quả sinh, trạng thái bị chặn, bản được lưu, dấu vết nhận, thời gian và số gọi. Dừng ở điểm sản phẩm không cho đi tiếp. Không sửa tay dữ liệu lỗi để đi tiếp. Đọc phần đã quan sát được kể cả phần bị từ chối. Khôi phục và PDF là kiểm tương thích riêng, không thêm lệnh sinh vào G2.

## 5. Đối chứng để phân biệt nguyên nhân

Các phép thử sau chỉ dùng bộ phát triển công khai hoặc tình huống hư cấu mới. Có hai lần cho mỗi ô với seed 1219 và 1220 trong công cụ chẩn đoán cục bộ. Mỗi đầu vào × biến thể × seed tạo cặp 3B và 7B. Kiểm mã băm yêu cầu cuối gồm cả schema nối vào system và `format`. Trong mỗi cặp chỉ thay model. Trong công cụ chẩn đoán, chèn seed ở đầu ra HTTP cục bộ trước khi gửi và đối chiếu payload thực. Không thay seed trong luồng chính. Khóa A và các đường cũ theo cùng yêu cầu tham chiếu của 3B đã lưu ở B0. Giữ tham số, prompt, schema và ngữ cảnh giống nhau giữa hai model trong từng biến thể. Thay đổi nào cần đổi cả prompt lẫn schema phải ghi thành một gói. Không trộn với bảng G2.

| Nhiệm vụ | Đầu vào cố định | Biến thể | Số lần gửi tối đa cho cả hai model |
|---|---|---|---:|
| Lập khung | 16 đề L theo bốn hướng | A hợp đồng đầy đủ cũ, B đầy đủ kèm ràng buộc, C ba mốc cùng ràng buộc | 16 × 3 × 2 × 2 = 192 |
| Góp ý khung | 8 cặp khung đúng và sai khác đúng một chi tiết, cân bằng hướng | Cũ và mới trên đúng bản có thẻ, gồm sai kết, vai, câu trích, phủ định | 16 × 2 × 2 × 2 = 128 |
| Làm rõ chéo tiếng | 8 đề L hai chiều chéo | Cũ và cách trình bày nguồn, đích, cụm giữ nguyên mới | 8 × 2 × 2 × 2 = 64 |
| Viết cảnh | 8 dàn cảnh cố định, hai mỗi hướng, gồm ca im lặng | Cũ và gói ràng buộc trên cùng nguồn, cùng hợp đồng cảnh chung | 8 × 2 × 2 × 2 = 64 |
| Rút thoại | 8 câu tự do cố định, hai mỗi hướng | Trả cả khối và chỉ trả câu mới | 8 × 2 × 2 × 2 = 64 |

- Khi kiểm bộ lọc, dùng thêm cặp đầu ra đúng và sai khác đúng một yếu tố. **Không gọi model** khi phát lại. Đọc riêng tác động của việc bỏ nhãn hậu kiểm rỗng, sửa bộ tách vế và đổi kiểm trích dẫn trên cùng bản thô. Không phát lại JSON vào schema khác rồi coi lỗi ép kiểu là lỗi sáng tác.
- A→B ước lượng tác dụng của cách truyền yêu cầu. B→C đo thay đổi gói schema và chỉ dẫn tương ứng. Không gán toàn bộ thay đổi cho một tên trường. Nếu cần tách thêm, phải ghi thành thí nghiệm riêng. Cho cả hai bộ kiểm chạy lại **cùng đầu ra** tương thích, không gửi lại model. Báo lỗi đã có trong bản thô, lỗi sau lắp ghép và lỗi chỉ do kiểm sai.
- Để tái lập phép đọc hẹp trên L, mỗi đề có bốn điểm, mỗi điểm được tính trọn khi đủ mọi vế. L1 gồm mua quả vải, hai túi khiến Huy dắt xe, Huy đặt túi và mẹ thấy vết tay, mẹ kéo ghế mời con. L2 gồm mẹ đặt vé, con cất túi áo, dừng ở cửa chưa quyết, mẹ nói rồi con đáp. L3 gồm Mara đặt ô lên ghế, Owen lấy và giữ, cửa đóng và chưa quyết, Mara nói rồi Owen đáp. L4 gồm An trao bản mẫu tại VinUni, giữ chữ trên bảng, An nói đúng nguyên văn, tay dừng ở công tắc chưa bật. “Đạt hẹp” cần đầu ra hợp lệ, đủ 4 điểm trên ba mốc, đúng tiếng kể chính và không mâu thuẫn rõ.
- So 4 chi tiết mỗi đề (64 điểm mỗi biến thể mỗi lần), đạt hẹp, tự chốt kết trên 12 lượt liên quan, giữ đúng vật, chủ thể, đúng tiếng, chép nguồn chéo tiếng, mất chi tiết và điểm dừng. Góp ý đo phát hiện đúng trên 8 khung sai, báo nhầm trên 8 khung đúng, trích đúng và sửa đúng. Một phản hồi không hợp lệ là không phát hiện trên ca sai, cũng không được tính xác nhận đúng trên ca sạch. Rút thoại đo số câu thực sự ngắn hơn, đúng nghĩa và chỉ đổi một khối.
- **Quy tắc chọn trước khi mở K.** Chọn khung gọn riêng từng model nếu số bản đạt hẹp tăng so với B ở ít nhất một seed và không giảm ở seed còn lại, số chi tiết đúng và số lượt đạt chéo tiếng không giảm ở từng seed, không thêm lỗi nghiêm trọng lọt qua và các trường người viết cần vẫn dùng được. Nếu không, dùng hợp đồng đầy đủ có ràng buộc. Ghi kết quả mọi nhánh. Tiêu chí này chỉ chọn ứng viên.
- Với góp ý và sửa thoại, xét từng model và từng seed. Số phát hiện có dẫn chứng hoặc số bản ngắn hơn giữ nghĩa phải tăng ở ít nhất một seed và không giảm ở seed còn lại. Không tăng báo nhầm, không để lọt gợi ý sai hoặc thay đổi ngoài khối. Với làm rõ và viết cảnh, áp dụng cùng nguyên tắc cho số bản đủ ý và đúng tiếng. Báo riêng hai chiều chéo, không che suy giảm một chiều bằng chiều kia. Nếu không có bằng chứng lợi ích, giữ đường cũ tương thích ở thành phần tùy chọn, vẫn giữ kiểm an toàn. Nếu phát hiện hồi quy an toàn, sửa và kiểm lại trước khi khóa.
- Không suy tác dụng riêng của kích thước model từ hai luồng ứng dụng khác nhau. Báo riêng chênh lệch trên cùng yêu cầu, chênh lệch so với B0 của chính model và chênh lệch hai cấu hình sản phẩm.

## 6. Ngân sách, tính toàn vẹn và kết luận

| Khoản | Hành trình riêng | Trần gửi thật |
|---|---:|---:|
| G2 mới gồm B0, ứng viên và xác nhận | 2 × 3 × 32 = 192 | 6.144 |
| Thêm H cũ để đối chiếu, tái dùng kết quả L trong cùng đợt | 2 × 3 × 16 = 96 | 3.072 |
| Đối chứng từng nhiệm vụ | Không tính hành trình | 512 |
| **Tổng trần đề xuất cho chiến dịch mới** | **288** | **9.728** |

Trần riêng của 3B trong đợt cũ là 3.136 lần. Bảng trên là dự toán mới cho cả hai model, chưa chạy, không cộng ngân sách còn dư và không lấy trần làm chi phí dự báo. Đợt 3B cũ mất trung bình 124,2 giây mỗi hành trình G2 và 105,9 giây ở xác nhận. Nếu giữ đúng hai mức này, 48 lượt 3B mất khoảng 85–99 phút. Đây chỉ là mốc tham khảo, không suy sang 7B. Ước lượng thời gian sau B0 từ số cảnh, số bước và thời gian thực theo từng model. Hai người đọc cần tối thiểu 576 phiếu hành trình trước phân xử, chưa kể phép thử từng nhiệm vụ. Cập nhật dự toán trước đo chính thức. Thiếu ngân sách thì ghi rõ phần thiếu, không giảm mẫu số hoặc tự nâng trần.

- Mỗi lần gửi thật gồm cả timeout và phản hồi lỗi. Lượt bị chặn trước khi gửi, cache, phát lại và giả lập ghi từng loại riêng. Từ chối gửi lần 33. Trường hợp kết quả chưa rõ không tự gọi lại. Nếu công cụ sai, giữ bản ghi và nhãn lỗi, cách ly cả đợt bị ảnh hưởng, sửa rồi khóa lại theo ngân sách mới. Không ghép các lần chạy hoặc chạy bù riêng ca xấu.
- [Phiếu chấm](phieu-cham.md) quy định người đọc, sai khác, mẫu số và chi phí. Chỉ tổng hợp sau khi kiểm đủ khóa duy nhất, số bước và chữ ký cấu hình. Nếu không đủ dữ liệu hay người đọc, nêu rõ độ tin cậy và phần chưa xác nhận, không tự cấp trạng thái đạt.
- Nếu cả hai trượt, giữ thử nghiệm AI tắt và xếp lỗi theo bước đầu làm sai. Nếu chỉ một model đạt, chỉ đề xuất thử đúng cấu hình đó. Nếu cả hai đạt, ưu tiên cấu hình ít lỗi giữ nghĩa, ít chặn nhầm, rồi đến độ trễ p95 và chi phí trên lượt đạt. Nêu rõ trường hợp ngang nhau. Nếu bảng hồi quy phát hiện lỗi nghiêm trọng, dừng đề xuất mở rộng và điều tra riêng dù bảng mới đạt. Luôn ghi riêng kết quả từng bảng.
- G2 là quyết định về cấu hình đã đo với mẫu nhỏ. Dù đạt, không tự bật cờ, đổi model mặc định, phát hành, chạm `main` hoặc production.

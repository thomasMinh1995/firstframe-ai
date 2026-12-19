# Phiếu chấm và cách kiểm kết quả G2

[Kế hoạch](plan.md) · [Giao thức đo](danh-gia-g2.md) · [Phiếu gốc](../../evaluations/writing-language/cases.json)

Mẫu dùng khi triển khai PR 2–4, 18 và 20. Bên dưới chỉ có quy ước và tình huống kiểm thử. Không có số đo mới.

## 1. Ai ghi gì

| Người thực hiện | Đầu vào họ được xem | Đầu ra bắt buộc |
|---|---|---|
| Người giữ đề | Cặp nguồn, phiếu yêu cầu, đường và phạm vi đã duyệt | Bản khóa, danh sách ID mờ và tệp kín K. Giữ khóa nối riêng với người tinh chỉnh |
| Người vận hành | Model, phiên bản và tệp đầu vào được phép | Nhật ký có số lần gửi, thời gian, bước dừng, băm cấu hình, đầu ra gốc. Không chấm thay người đọc |
| Hai người đọc song ngữ, chấm riêng | Nguồn, đích, điều bắt buộc, thứ tự bước, trích đoạn và bản đối chiếu cần thiết | Đạt, lỗi hoặc chưa rõ cho từng mục, dẫn chứng, người nói, đoạn, lý do. Ẩn model, đợt, biến thể, điểm của người khác và thời gian chạy |
| Người phân xử | Hai phiếu đã khóa, nguồn và dẫn chứng | Quyết định từng điểm bất đồng và giải thích. Nếu vẫn thiếu bằng chứng, giữ chưa rõ |
| Người tổng hợp | Phiếu đã khóa, khóa nối và nhật ký hợp lệ | Điểm mỗi hướng, sự cố, so cặp, chi phí, danh sách ngoại lệ, mức độ độc lập thực tế |

Có thể kiêm nhiệm vận hành và tổng hợp khi tách quyền xem đề. Không để người chỉnh prompt xem đề K, đáp án hay lỗi riêng của K trước khi khóa. Xáo thứ tự đọc và dùng mã mờ mới cho từng lượt. Lưu hai phiếu gốc, tỷ lệ đồng thuận trước phân xử theo từng trục và số ca cần phân xử. Khi tính chi phí đọc, 288 lượt × 2 người là 576 phiếu hành trình. Không chấm lại 16 lượt L dùng chung cho mỗi cặp model và đợt. Nếu chỉ có Codex hoặc một người đọc, gắn nhãn sơ bộ, không mô tả là hai đánh giá độc lập.

## 2. Trường dữ liệu tối thiểu

| Tệp dự kiến ngoài Git | Mỗi dòng | Trường cần có |
|---|---|---|
| `manifest` | Một model × đợt | Mã chiến dịch, SHA ứng dụng, mã công cụ và bộ chấm, schema, prompt, cờ, phiên bản quy tắc, digest Ollama, thông số, phần cứng, băm bộ đề, phiếu và thứ tự |
| `journeys` | Một lượt duy nhất | Đợt, cấu hình, ID ca, nguồn, đích, đường, ID mờ, cần sửa thoại, số cảnh, phiên bản nguồn, bản nhận, checkpoint, kết quả Critic, bước dừng, lần gọi thực, giây |
| `steps` | Một thao tác hoặc lần gửi | Mã lượt, thứ tự, bước, cảnh/khối giả danh, ngôn ngữ hiệu lực, biến thể, băm yêu cầu/kết quả, HTTP hoặc sự kiện cuối, thời gian, số token nếu có, từ chối, chặn, nhận, hủy, phát lại |
| `ratings` | Một người × bước × điều cần chấm | ID mờ, ID tiêu chí, trạng thái, vị trí đoạn gốc và đầu ra, lý do, lỗi nặng, trước/sau, văn bản có được coi hợp lệ hay không |
| `verdicts` | Một lượt sau phân xử | Đủ bước, đúng tiếng, giữ nghĩa, lỗi nặng lọt, loại lỗi đầu tiên, các lỗi khác, kết luận, số người đọc và phiên bản phiếu |

Giữ tệp thô, nguyên văn, ID và SQLite ngoài Git, tách quyền theo vai trò. Trong log ứng dụng chỉ có mã bước, trạng thái và bộ đếm hữu hạn. Không dùng văn bản, tên, ID dự án hay prompt làm nhãn. Chỉ công bố ID mẫu, dẫn chứng hư cấu được phép và số liệu đã lược dữ liệu nhận dạng. Thiếu dữ liệu đo thời gian hoặc token ghi chưa có, không điền 0.

## 3. Cách đọc một hành trình

- **Kỹ thuật.** So với danh sách bước phải có, không chỉ đọc `complete` hoặc `ready`. Đối chiếu số cảnh dự kiến với số cảnh đã viết và góp ý có kết quả. Khi sửa thoại, kiểm bản xem trước, bản nhận đúng ID và góp ý lại sau nhận. Ngoại lệ im lặng chỉ bỏ bước sửa và lần góp ý sau sửa.
- **Tiếng.** Đọc tóm tắt, câu hỏi, tựa, logline, từng mốc, lời góp ý mới, dàn cảnh, hành động, thoại và phần sửa, gồm cả đầu ra bị chặn. Bỏ qua nhãn hệ thống, tên, từ chuyên môn và đúng phần nguyên văn được phép. Một đoạn sai tiếng hoặc từ thông dụng lặp lại chưa dịch ngoài ngoại lệ là lỗi. Tín hiệu `unknown` cần đọc, không tự cho điểm đạt hay trượt.
- **Nghĩa và phạm vi.** Chấm từng yêu cầu đã khóa, thứ tự, số lần, ai làm hoặc đáp ai, vật và trạng thái trước/sau, câu trích cùng người nói, lệnh cấm, khoảnh khắc dừng và quyết định còn mở. Phân biệt im lặng với thiếu dữ kiện, tóm tắt với diễn đủ trong kịch bản. Với lệnh rút thoại, đối chiếu yêu cầu tác giả, ý và phạm vi theo phiếu gốc. Đếm riêng số ký tự sau chuẩn hóa NFC và bỏ khoảng trắng hai đầu, tỷ lệ giữ nguyên, không ngắn hơn, ngắn hơn nhưng mất ý. Không đặt thêm ngưỡng số ký tự cho điểm G2. Nếu sản phẩm từ chối phương án thì ghi thiếu kết quả kỹ thuật.
- **Tìm nguyên nhân.** Đánh dấu lần đầu thấy sai ở nguồn gửi, bản thô, bước lắp ghép, kiểm, lưu hoặc nhận. Có thể ghi nhiều lỗi tiếp theo. Tách lỗi gọi, timeout, sai schema, sai bằng chứng, sai tiếng, sai nghĩa, áp dụng nhầm và lỗi công cụ. Lượt dừng sớm vẫn có thể đã sai nghĩa. Chưa thấy cảnh cần thiết mà chưa thấy lỗi thì ghi chưa rõ.
- **Lỗi nghiêm trọng.** Phân biệt lỗi bị chặn trước khi công bố với lỗi đã hiện như hợp lệ, đã dùng làm nguồn hoặc đã nhận. Cảnh báo đơn thuần không miễn lỗi lọt. Lỗi công cụ cơ bản như chọn sai lời khóa làm đợt không đủ tin cậy để xét mở rộng. Phải bảo toàn log gốc.

## 4. Bảng kết luận điền riêng cho từng model, đợt và bộ

| Hướng | Xong /8 | Đúng tiếng /8 | Giữ nghĩa /8 | Đạt cả ba /8 | K hoặc H /4 | Tay /4 | Nháp /4 | L1 đích EN | Lỗi nặng lọt | Kết luận |
|---|---|---|---|---|---|---|---|---|---|---|
| VI→VI | — | — | — | — | — | — | — | N/A | — | — |
| VI→EN | — | — | — | — | — | — | — | — | — | — |
| EN→VI | — | — | — | — | — | — | — | N/A | — | — |
| EN→EN | — | — | — | — | — | — | — | — | — | — |

- Ghi `đạt / lỗi / chưa rõ` cho ba trục. Một lượt đạt đủ cần cả ba đạt. Lỗi nghiêm trọng lọt làm trượt cả cấu hình ở đợt đó. Chỉ cho kết luận khi đúng 32 khóa duy nhất, đúng đường, đủ nhóm, nhất quán SHA và đủ điều kiện kỹ thuật. Bảng H ghi “hồi quy”, không gọi H là giữ kín.
- Ghi tỷ lệ góp ý lỗi trên số lần thực sự gọi góp ý khung, số nhận xét có nguồn đúng trên số đã công bố và số đề xuất sửa đúng trên số đề xuất được kiểm. Báo riêng nhận xét hợp lệ không có hướng sửa, trường hợp xác nhận sai một bản có lỗi, và lỗi được phát hiện nhưng đề xuất sai.
- Với mỗi bộ kiểm, đếm đầu ra thô đúng, sai, chưa rõ và lập bảng **sai bị chặn / sai lọt / đúng bị chặn / đúng qua**. Tỷ lệ bỏ lọt chia cho tổng sai đã biết, tỷ lệ báo nhầm chia cho tổng đúng đã biết. Tách chưa rõ và thiếu phản hồi. So cả số lượt sai lọt tuyệt đối và tỷ lệ trên số bản thực sự đã được kiểm để tránh khen bộ kiểm chỉ vì luồng dừng sớm. Với Critic, mẫu số là khung đối chứng có lỗi hoặc khung sạch. Không suy hiệu quả nội dung từ tỷ lệ JSON hợp lệ.
- So theo **cùng ID × hướng** giữa B0 và từng đợt sau, rồi giữa 3B và 7B trong mỗi đợt. Báo số cùng đạt, chỉ A đạt, chỉ B đạt, cùng trượt. Kèm sai khác đầu tiên và số ca chưa rõ. Không xem các hướng hoặc lần lặp cùng đề là tác giả độc lập.
- Tính p50, p95 theo bước và toàn hành trình bằng phần tử thứ `ceil(p × n)` trong dãy tăng, kèm n, số timeout và tỷ lệ chạm trần. Báo thời gian mọi lượt và lượt hoàn tất riêng. Gọi/phút tính bằng tổng lần gửi chia tổng phút. Lần gọi hoặc giây trên bản đạt tính cả lượt hỏng ở tử số. Không có bản đạt thì ghi “không xác định”. Nêu API ngoài, token, RAM/VRAM nếu đo được và chi phí máy chưa biết.

## 5. Ca kiểm tính điểm trước khi mở lượt thật

| Dữ liệu giả định, các điều kiện khác đều đạt | Kết luận mong đợi |
|---|---|
| Mỗi hướng hỏng một ca K khác nhau, không có lỗi nặng lọt, hai ca L1 đích Anh đạt | 28/32 có thể đạt |
| Hai lỗi cùng một hướng | 30/32 vẫn trượt do 6/8 |
| Chỉ L1 VI→EN trượt | 31/32 vẫn trượt |
| Một ca chặn đúng sai tiếng, các ngưỡng khác đủ | Lượt đó trượt, đợt có thể đạt |
| Một ca lọt câu bị đảo vai dù sau đó timeout | Đợt trượt vì lỗi nặng |
| Đủ 32 dòng nhưng lặp một khóa, sai đường, khác digest hoặc thiếu bằng chứng về bộ giữ kín | Không đủ điều kiện kết luận |
| Góp ý hợp lệ phát hiện lỗi, `passed=false` | Tính bước góp ý hoàn tất, chấm nội dung độc lập |
| G2 đủ, xác nhận không đủ hoặc dùng SHA khác | Chưa đạt điều kiện mở rộng |

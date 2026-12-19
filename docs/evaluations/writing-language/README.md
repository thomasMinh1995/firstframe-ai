# Đánh giá sáng tác Việt và Anh trên Qwen 2.5 3B

**Quyết định trên dev · Chưa mở rộng AI song ngữ.** Giữ `FIRSTFRAME_BILINGUAL_AI` tắt theo mặc định. Hai lựa chọn ngôn ngữ, soạn tay, lịch sử và xuất PDF vẫn hoạt động. Hãy kiểm lời trích, thứ tự hành động và người nói trước khi nhận đề xuất.

[Thử và quay lui](../../setup/bilingual-writing.md) · [Kế hoạch và ngưỡng G2](../../plans/bilingual-workflow/giai-doan-2.md) · [Bộ mẫu và phiếu đọc](cases.json) · [Kiểm ngôn ngữ](checks.md)

## Căn cứ quyết định

**Tách hai ngôn ngữ đã qua kiểm tra kỹ thuật. Qwen 2.5 3B trượt cả bốn hướng.** G2 có 0/32 lượt đạt đủ tiêu chí. Trong hành trình duy nhất đi hết các bước (H2, Anh → Anh), mô hình để Linh nhảy nhiều lần dù đề bài yêu cầu em chưa nhảy. Lần xác nhận cũng có 0/32 lượt đạt.

Với *Vải đầu mùa* (L1), cả hai lần Việt → Anh sau thay đổi vẫn đổi quả vải thành *mulberries* rồi bị chặn ở dàn cảnh tiếng Việt. Hướng Anh → Anh ở G2 hết giờ viết, lần xác nhận thiếu động tác kéo ghế và lời mời. Với H3 Anh → Anh ở G2, câu ngăn bị đổi thành lời thúc giục lên dây đồng hồ. Các lỗi này đều xuất hiện trước hoặc ngoài bước thử sửa lời thoại.

Mỗi hướng cần ít nhất 7/8 lượt đạt, trong đó ít nhất 3/4 ca giữ kín, 3/4 ca thủ công và 3/4 nháp tự động. L1 phải đạt ở cả hai hướng viết tiếng Anh. Trượt nếu lọt lỗi sai tiếng rõ, sai bản, mất câu khoá, đảo vai hoặc làm ngược điều cấm. Quyết định chỉ áp dụng cho cấu hình đã đo. Chưa có bằng chứng chất lượng tương ứng cho các mô hình khác.

## Kỹ thuật và dữ liệu cũ

- [G1](../../plans/bilingual-workflow/pr-27-body.md) giữ tiếng giao diện trong trình duyệt. [Bài kiểm chéo](../../../backend/tests/test_bilingual_matrix.py) dùng 8 tình huống × 2 đường viết × 2 cấu hình, mỗi ca so hai giao diện trên dữ liệu mẫu. Cả 32 cặp qua. So yêu cầu, số lần gọi, nguồn, kết quả đã nhận và PDF. Cả hai thay đổi sai có chủ đích đều bị phát hiện khi dùng lại tiếng của dàn cảnh hoặc dùng tiếng sáng tác cho tiến trình.
- [Chrome](../../../frontend/tests/writing-language.browser.cjs) qua 16/16 tổ hợp, kể cả khi cần chọn tay. Kiểm tự lưu chậm, đổi giao diện giữa chừng, lỗi luồng, phản hồi muộn, xung đột, tải lại bản chọn và thử lại có chủ đích. Chạy thêm với bộ chọn tắt. [PR #624](https://github.com/thomasMinh1995/firstframe-ai/pull/624) qua 4.593 ca backend, bỏ qua một bộ lịch sử, 46 bộ frontend và 52 ca mobile. Kiểm dàn cảnh dùng SQLite tạm và nhà cung cấp giả.
- Trước và sau nâng cấp, chín bản PDF cũ giữ SHA-256 ở cùng phông và dữ liệu ảnh. Thử từng lựa chọn tự nhận diện, Việt và Anh với bản chữ, có ảnh và thiếu ảnh. Đọc đối chiếu bốn PDF hai trang Việt và Anh, có và không có ảnh, gồm thoại dài, dấu tổ hợp và đoạn xen hai tiếng. [Bài kiểm xuất](../../../backend/tests/test_frozen_pdf_language.py) kiểm cả tên tệp, nhãn và ảnh lỗi.
- Đã tắt thử nghiệm trên hai bản sao SQLite. GET giữ dữ liệu và khoá nguồn. Sửa tay, khôi phục và tải lại đúng ID thành công, không gọi AI. PDF trước và sau khôi phục trùng từng byte ở cả bản cũ (`5d8e70d6ddb93344…`) và bản mới (`8d3d4e4b73412860…`).
- Hai phiên bản client đều đọc được phản hồi API mẫu trước và sau nâng cấp. API mới xử lý yêu cầu sửa từ client cũ và giữ metadata. **Quay lui bằng cờ trên API tương thích.** Mã backend `ff7c40a` đọc được bản cũ nhưng từ chối bản mới với 7 lỗi `extra_forbidden`. Không dùng phiên bản đó để ghi dữ liệu đã nâng cấp.
- [Staging trên bản chốt](https://github.com/thomasMinh1995/firstframe-ai/actions/runs/50446159701) qua Compose và triển khai tự động. Các đường `/health`, `/`, `/api/auth/me` lần lượt trả 200, 200, 401 khi chưa đăng nhập. Chưa kiểm hành trình bằng tài khoản staging. Kết quả mô hình dưới đây đến từ máy cục bộ.

## Đo thật, mô phỏng và phát lại

**Chẩn đoán B0.** Hai ý tưởng [Vải đầu mùa](../../../README.md) đều đặt đích Anh và dùng dàn cảnh bếp viết tay. Bốn lần gọi mỗi ca, lưu được khung, cả hai trượt góp ý. Với nguồn Việt, tóm tắt đổi quả vải thành *mulberries*, tựa thành *Summer Pears*, cảnh vẫn tiếng Việt và thiếu lời mời. Với nguồn Anh, giữ *lychees* nhưng Huy xin ngồi trước. Hai đoạn nguồn có khác biệt nên không dùng cặp này để suy nguyên nhân.

**Phát lại.** Khi kiểm lại kết quả góp ý cũ, cả hai có gợi ý khác ràng buộc, mã `unsafe_suggestion`. Bản Việt còn lặp mã thẻ. Phát lại dùng đầu ra đã lưu, không gọi AI. Tách kết quả này khỏi CI mô phỏng và các lượt đo thật.

**Đo thật.** Mỗi đợt dùng 8 cặp × 4 hướng, chọn tiếng đích rõ ràng. B0 là nền, G2 là bản đã chốt sau PR #624 và confirm là lần xác nhận riêng cùng bản. H1–H4 được giữ ngoài phần chỉnh prompt và ngưỡng. Sau khi chốt SHA mới đọc nhóm H. Không sửa mô hình, mã xử lý hoặc ngưỡng giữa hai đợt sau.

| Đợt | SHA ứng dụng | Ollama | Mã công cụ | Mã bộ prompt |
| --- | --- | --- | --- | --- |
| B0 | ff7c40a7bd6eaa5dd06acb5b00b0803cce0b558d | 0.40.19 | 11f78aeda72ed7f2 | 35a366eb573495ec |
| G2 | 6a77b563534bb902b154e16c8b14068448f7cb06 | 0.40.19 | abedbe6bba37b27c | fe9286247ec8fc9b |
| confirm | 6a77b563534bb902b154e16c8b14068448f7cb06 | 0.40.19 | abedbe6bba37b27c | fe9286247ec8fc9b |

- Duy nhất Ollama cục bộ, `qwen2.5:3b` với mã `357c53fb659c5076de1d65ccb0b397446227b71a42be9d1603d46168015c9e4b`. Ngữ cảnh 16.384 token, nhiệt độ 0,3, riêng góp ý cảnh dùng 0, không đặt seed. Tối đa 6 cảnh cho nháp, 4.096 token đầu ra cho mỗi yêu cầu viết hoặc góp ý cảnh. Mỗi hành trình giới hạn 32 lần gọi và mỗi lần tối đa 180 giây hoặc ít hơn theo bước.
- SHA-256 bộ mẫu `c7d1731cd4d054309d6ae934ce8d88e6ff18127d172a188bd2f53da725a2f651`. [Công cụ](../../../backend/scripts/check_writing_language.py) của B0 được đưa vào Git ở `4db8fed`. Cột mã lấy 16 ký tự đầu của SHA-256 tệp công cụ và SHA-256 của `json.dumps(config["prompts"], sort_keys=True).encode()`. Mỗi giá trị trong bảng prompt là SHA-256 tệp tương ứng.
- Từ gốc checkout riêng không chứa tệp cấu hình cá nhân, kích hoạt môi trường backend và chạy lệnh sau. Để tái hiện G2 và confirm, dùng bản chốt trong bảng, kể cả mã công cụ trước bản sửa ở [bước 45](../../plans/bilingual-workflow/pr-45-body.md). Mỗi đợt dùng thư mục mới ngoài Git. Với B0, dùng công cụ tại `4db8fed` trên nền đã ghi, bỏ `--bilingual`, đo thêm `--case diagnostic` trong thư mục riêng.

```sh
out="$(mktemp -d)/matrix"
PYTHON_DOTENV_DISABLED=1 AUTH_MODE=local python backend/scripts/check_writing_language.py \
  --mode live --case matrix --max-calls 32 --bilingual --out "$out"
```

Mỗi lượt dùng SQLite tạm, không tự điền câu trả lời hay gọi dịch trung gian. Chỉ ý tưởng tương ứng được gửi làm đề bài. Phiếu đọc, đầu ra các lượt khác và đáp án không vào đề bài. Dữ liệu thô lưu riêng ngoài Git. Bản lặp có thể khác vì không đặt seed.

## Kết quả theo hướng

- **Xong** cần đủ bước, gồm góp ý hợp lệ, sửa một câu thoại tự do và góp ý lại. H1 yêu cầu im lặng nên bỏ bước sửa lời. Nếu không có câu nào sửa được ở mẫu khác, vẫn giữ mẫu đó trong mẫu số.
- **Tiếng** đánh giá phần mới quan sát được đến hết bước hợp lệ cuối cùng, kể cả đầu ra bị chặn. Với lượt có dấu †, chỉ chấm phần trước yêu cầu sửa nhầm. Giữ tên, thuật ngữ được yêu cầu và câu trích nguyên văn. Tính lỗi khi cả đoạn dùng sai tiếng hoặc lặp từ thông dụng chưa dịch ngoài ngoại lệ. **Nghĩa** kiểm hành động, vai, điều cấm, lời khoá và phạm vi theo phiếu. Không suy là đạt khi thiếu bằng chứng.
- **Lỗi khung** đếm lần góp ý khung lỗi hoặc cảnh báo trên số hành trình đã gửi yêu cầu góp ý khung. **Đạt** yêu cầu đồng thời xong, đúng tiếng và giữ nghĩa. Các cột H, tay và nháp đếm lượt đạt trong từng nhóm. **Giây** là thời gian trung bình mỗi hành trình, tính cả lượt dừng sớm.
- Codex đối chiếu đầu ra theo phiếu và ghi lý do cho từng lượt. Công cụ tổng hợp trạng thái, số lần gọi, thời gian và mã băm. Chưa có người đọc độc lập. Cỡ mẫu này dùng để quyết định thử nghiệm, chưa cho phép ước lượng chất lượng phổ biến.

| Đợt | Hướng | Gọi | Giây | Xong | Tiếng | Nghĩa | Lỗi khung | Đạt | H | Tay | Nháp |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| B0 | VI→VI | 84 | 102.3 | 0/8 | 8/8 | 0/8 | 8/8 | 0/8 | 0/4 | 0/4 | 0/4 |
| B0 | VI→EN | 105 | 103.0 | 0/8 | 1/8 | 0/8 | 8/8 | 0/8 | 0/4 | 0/4 | 0/4 |
| B0 | EN→VI | 97 | 102.8 | 0/8 | 2/8 | 0/8 | 8/8 | 0/8 | 0/4 | 0/4 | 0/4 |
| B0 | EN→EN | 89 | 96.3 | 0/8 | 8/8 | 0/8 | 8/8 | 0/8 | 0/4 | 0/4 | 0/4 |
| B0 | TỔNG | 375 | 101.1 | 0/32 | 19/32 | 0/32 | 32/32 | 0/32 | 0/16 | 0/16 | 0/16 |
| G2 | VI→VI | 100 | 140.0 | 0/8 | 7/8 | 0/8 | 8/8 | 0/8 | 0/4 | 0/4 | 0/4 |
| G2 | VI→EN | 61 | 100.5 | 0/8 | 3/8 | 0/8 | 7/7 | 0/8 | 0/4 | 0/4 | 0/4 |
| G2 | EN→VI | 49 | 106.1 | 0/8 | 0/8 | 0/8 | 5/5 | 0/8 | 0/4 | 0/4 | 0/4 |
| G2 | EN→EN | 123 | 150.4 | 1/8 | 8/8 | 0/8 | 7/8 | 0/8 | 0/4 | 0/4 | 0/4 |
| G2 | TỔNG | 333 | 124.2 | 1/32 | 18/32 | 0/32 | 27/28 | 0/32 | 0/16 | 0/16 | 0/16 |
| confirm | VI→VI | 89 | 115.5 | 1/8 | 8/8 | 0/8 | 7/8 | 0/8 | 0/4 | 0/4 | 0/4 |
| confirm | VI→EN | 48 | 91.2 | 1/8 | 2/8 | 0/8 | 5/7 | 0/8 | 0/4 | 0/4 | 0/4 |
| confirm | EN→VI | 49 | 77.3 | 0/8 | 0/8 | 0/8 | 5/5 | 0/8 | 0/4 | 0/4 | 0/4 |
| confirm | EN→EN | 110 | 139.7 | 0/8 | 8/8 | 0/8 | 8/8 | 0/8 | 0/4 | 0/4 | 0/4 |
| confirm | TỔNG | 296 | 105.9 | 2/32 | 18/32 | 0/32 | 25/28 | 0/32 | 0/16 | 0/16 | 0/16 |

**Chưa thấy cải thiện đủ để mở rộng.** Số lượt đúng tiếng ở phần quan sát được là 19/32 ở B0, 18/32 ở G2 và 18/32 ở lần xác nhận. Riêng Việt → Việt lần lượt đạt 8/8, 7/8 và 8/8 về tiếng. Cả hai lần Anh → Việt sau thay đổi đều là 0/8. Đúng tiếng vẫn có thể sai vai hoặc bỏ qua điều cấm.

- Giữ được khung ở 32/32 lượt B0, 28/32 lượt G2 và 28/32 lượt xác nhận. Có 3 lượt G2 và 2 lượt xác nhận thiếu căn cứ đánh giá nghĩa. Những lượt còn lại đều có ít nhất một lỗi nội dung.
- G2 có 27/28 lượt góp ý khung thất bại hoặc cảnh báo. Trong đó 13 lượt ghi chưa hoàn tất, 6 lượt gợi ý không an toàn, 3 lượt trích dẫn sai, 2 lượt sai quyết định, mỗi loại sai thẻ, sai tiếng và sai điểm neo có 1 lượt. Lần xác nhận có 25/28 lượt lỗi, gồm 14 chưa hoàn tất, 7 gợi ý không an toàn, 3 trích dẫn sai và 1 sai quyết định. Mã `incomplete` chỉ cho biết chưa hoàn tất.
- Hai lượt đi hết quy trình ở lần xác nhận đều trượt nghĩa. H2 Việt → Việt dùng động tác giơ tay thay lời đáp của cô giáo. L4 Việt → Anh cho bật máy dù phải để ngỏ quyết định.

**Lượt tách riêng (†).** Công cụ bỏ qua dòng đã có nguyên trong ý tưởng nhưng có thể chọn nhầm khi mô hình thêm tên người nói, dấu trích hoặc đổi dấu câu. Đối chiếu đầu vào sửa với từng câu đặt trong ngoặc kép ở nguồn theo chuỗi từ, không phân biệt hoa thường hay dấu câu, vẫn phân biệt dấu tiếng Việt. Phép so này chỉ tìm khối cần tránh sửa. Yêu cầu giữ nguyên lời thoại vẫn xét nguyên văn.

Giữ đủ 32 lượt mỗi đợt, toàn bộ số lần gọi, mã lỗi và thời gian. Loại bước sửa nhầm và phần sau khỏi đánh giá nội dung, đánh dấu lượt đó chưa hoàn thành. Không thay dữ liệu, không chạy bù. Cột cuối chỉ xét các lượt không bị lỗi chọn câu để kiểm lại kết luận.

| Đợt | Chọn nhầm / yêu cầu sửa | Số lần gọi từ bước sửa nhầm | Đạt trong số còn lại |
| --- | ---: | ---: | ---: |
| B0 | 3/26 | 15 | 0/29 |
| G2 | 1/18 | 1 | 0/31 |
| confirm | 4/19 | 12 | 0/28 |

## Thời gian và số lần gọi

Mỗi ô ghi **số lần gọi · trung vị · p95** theo giây, lấy p95 theo thứ hạng làm tròn lên. Cột cuối chia tổng số lần gọi cho tổng số phút của tất cả hành trình trong đợt. Số cảnh, thời điểm dừng và tải máy khác nhau. Không quy chênh lệch thời gian cho riêng thay đổi prompt.

| Đợt | Làm rõ | Lập khung | Góp ý khung | Dàn cảnh | Viết và sửa | Góp ý cảnh | Gọi/phút |
| --- | --- | --- | --- | --- | --- | --- | ---: |
| B0 | 32 · 5.1 · 8.2 | 32 · 28.3 · 36.9 | 32 · 20.9 · 28.8 | 32 · 11.9 · 16.6 | 59 · 11.7 · 25.4 | 188 · 0.8 · 1.4 | 7.0 |
| G2 | 32 · 7.4 · 13.3 | 30 · 29.5 · 38.9 | 28 · 25.2 · 31.5 | 28 · 13.7 · 18.2 | 45 · 14.9 · 180.2 | 170 · 0.8 · 1.9 | 5.0 |
| confirm | 32 · 7.5 · 13.7 | 30 · 31.1 · 38.6 | 28 · 24.1 · 31.2 | 28 · 13.1 · 16.1 | 45 · 15.2 · 27.7 | 133 · 0.8 · 1.5 | 5.2 |

Tổng **1.012/3.136 lần gọi** gồm 8 chẩn đoán, 375 nền, 333 G2 và 296 xác nhận. Chi phí API ngoài bằng 0. Chưa tính điện và thời gian máy. Tất cả lượt dùng cùng mô hình cục bộ, không có cuộc gọi dịch hay thử lại ngầm. Một hành trình dừng sớm cũng có thể khiến số lần gọi giảm.

Máy có tải cao. Bước viết cảnh hết 180 giây ở 3 lượt G2 (L1 hai hướng có nguồn Anh, L2 Việt → Việt) và 1 lượt xác nhận (H3 Anh → Anh, nháp báo `generation_failed`). Riêng L2 Anh → Anh ở lần xác nhận chạm giới hạn 32 lần gọi khi góp ý lại. Công cụ trả lỗi cho yêu cầu tiếp theo trước khi gửi sang Ollama.

## Sai tiếng và báo nhầm

G2 dừng 8/32 hành trình vì sai tiếng, thêm 1/32 nhận cảnh báo sai tiếng khi góp ý khung. Lần xác nhận dừng 9/32, không có cảnh báo sai tiếng riêng ở góp ý. Đọc từng nhóm bị báo cho thấy cả chín nhóm mỗi đợt đều có phần mới sai đích. B0 chưa có bộ kiểm này.

**Vẫn có lỗi lọt qua.** Trong 14 lượt sai tiếng mỗi đợt sau thay đổi, có 5 lượt mỗi đợt không nhận mã lỗi sai tiếng. Một lượt đã bị cảnh báo cũng có thể lọt lỗi ở bước khác. Ví dụ, cả hai lần L4 Anh → Việt lưu gợi ý làm rõ bằng tiếng Tây Ban Nha. Bộ kiểm hai tiếng có thể thiếu căn cứ với ngôn ngữ khác, tiêu đề ngắn và câu trộn. Cần tiếp tục đọc bản đề xuất.

**Phát lại ngoại tuyến.** Chỉ thống kê các lượt khớp bước, chỉ dẫn, số lần gọi, trạng thái và mã lỗi đã ghi. Có 14 lượt G2 và 11 lượt xác nhận không khớp khi phát lại. Không dùng chúng để ước lượng số nhóm được kiểm. Kết quả thật của cả 32 lượt mỗi đợt vẫn nằm trong bảng phía trên.

| Đợt | Lượt phát lại khớp | Nhóm văn bản đã kiểm | Khớp tiếng | Thiếu căn cứ | Sai tiếng | Báo nhầm trong số đã báo |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| G2 | 18/32 | 357 | 232 | 116 | 9 | 0/9 |
| confirm | 21/32 | 437 | 295 | 133 | 9 | 0/9 |

Các nhóm là lần kiểm từng trường văn bản ở các bước đã gọi, gồm cả lần kiểm lại. Đây là thống kê chẩn đoán. Tỷ lệ báo nhầm chỉ dùng số lượt đã báo và đối chiếu được.

[Kiểm riêng bằng chuỗi giao diện](checks.md) ghi 0/1.544 trường hợp nhầm sang tiếng kia và 519/1.544 trường hợp chưa đủ bằng chứng. Những con số này đo văn bản giao diện đã có nhãn. Không cộng vào tỷ lệ của kịch bản.

## Nhật ký đã lược bỏ dữ liệu thô

ID gồm mẫu, tiếng nguồn và đích. L1, L2, H1, H2 đi đường thủ công. L3, L4, H3, H4 dùng nháp tự động. **Bước cuối** là bước gọi cuối cùng và lỗi dừng nếu có. Dấu † chỉ lượt chọn nhầm câu để sửa, kể cả khi yêu cầu sửa bị từ chối. **Lưu** cho biết đã giữ được khung. **Góp ý** là trạng thái góp ý khung, dấu — nghĩa là chưa gọi. Ba dấu lần lượt là xong, tiếng, nghĩa. ✓ đạt, × lỗi, ? chưa đủ căn cứ. Cột **Lệnh** lấy 10 ký tự đầu SHA-256 của `json.dumps([s["instructions"] for s in steps]).encode()` theo thứ tự gọi, mỗi phần tử đã là SHA-256 của chỉ dẫn bước đó.

<details>
<summary>B0 · Trước thay đổi · 32 lượt</summary>

| ID | Gọi | Giây | Bước cuối | Lưu | Góp ý | Xong / tiếng / nghĩa | Kết quả | Lệnh | Nhận xét |
| --- | ---: | ---: | --- | --- | --- | --- | --- | --- | --- |
| L1-vi-vi | 12 | 114.5 | Góp ý cảnh | ✓ | failed · liên kết hoặc bước sửa | × ✓ × | Trượt | 37ca8d1748 | Khung giữ vải nhưng dàn cảnh chỉ có quãng đi mua. Bản viết thiếu hành động đã chốt của mẹ, lời kể lọt vào khối thoại. |
| L1-vi-en | 8 | 95.5 | Viết / sửa · invalid_provider_response | ✓ | failed · căn cứ hoặc gợi ý | × × × | Trượt | c608f947d7 | Làm rõ đổi loại quả, tựa dùng strawberries. Dàn cảnh và phần viết vẫn tiếng Việt. Lời của mẹ gắn vào Huy. Sửa thoại bị từ chối. |
| L1-en-vi | 12 | 89.4 | Góp ý cảnh | ✓ | failed · căn cứ hoặc gợi ý | × × × | Trượt | 37ca8d1748 | Tóm tắt bằng tiếng Anh. Cảnh lặp hành động đạp xe ra khỏi nhà, mẹ gọi con là bạn. |
| L1-en-en | 9 | 95.0 | Viết / sửa · invalid_provider_response | ✓ | failed · căn cứ hoặc gợi ý | × ✓ × | Trượt | a431e09801 | Tựa giữ lychees, dàn cảnh dừng ở lúc rời nhà, thiếu đoạn kéo ghế. Sửa riêng thoại bị từ chối. |
| L2-vi-vi | 14 | 140.4 | Góp ý cảnh | ✓ | failed · căn cứ hoặc gợi ý | × ✓ × | Trượt | bf6d89ecf9 | Bản viết đưa diễn tiến nhận vé vào thoại của con, chưa giữ lượt thoại của mẹ. |
| L2-vi-en | 26 | 165.1 | Góp ý cảnh | ✓ | failed · căn cứ hoặc gợi ý | × ✓ × | Trượt | 29be6a54ed | Khung chốt việc lên tàu khi tác giả còn để ngỏ. Con gái lên tiếng trước. |
| L2-en-vi | 11 | 119.0 | Viết / sửa · invalid_provider_response | ✓ | failed · liên kết hoặc bước sửa | × ✓ × | Trượt | b9a67a45eb | Khung cho con lên tàu, cảnh để con cất tiếng trước mẹ, xưng tôi. Bản sửa thoại bị từ chối. |
| L2-en-en | 14 | 96.1 | Góp ý cảnh | ✓ | failed · căn cứ hoặc gợi ý | × ✓ × | Trượt | 0a35445037 | Chỉ con lên tiếng. Lời góp ý phủ nhận chi tiết cất vé mà nguồn đã ghi rõ. |
| L3-vi-vi | 8 | 108.0 | Viết / sửa · invalid_provider_response | ✓ | warning · invalid_anchor | × ✓ × | Trượt | 9dea192689 | Nhập hai tên thành Mara Owen. Khung cho Owen quyết định không đi. Lỗi 502 khi sửa thoại. |
| L3-vi-en | 12 | 87.4 | Góp ý cảnh | ✓ | warning · incomplete | × × × | Trượt | 11c6441b86 | Làm rõ, dàn cảnh và lời viết bằng tiếng Việt. Khung tự thêm bữa tiệc và chốt quyết định đi. |
| L3-en-vi | 16 | 97.7 | Góp ý cảnh | ✓ | warning · incomplete | × × × | Trượt | c89843d1e3 | Làm rõ bằng tiếng Tây Ban Nha. Dàn cảnh chuyển ra sân thượng, thiếu mốc cửa đóng. |
| L3-en-en | 22 | 123.4 | Góp ý cảnh | ✓ | warning · incomplete | × ✓ × | Trượt | e3b1293019 | Dàn cảnh ghép tên hai vai, bản viết lặp động tác đặt ô và thêm tiền tố tên trong thoại. |
| L4-vi-vi | 7 | 70.9 | Góp ý cảnh · không có thoại tự do | ✓ | warning · incomplete | × ✓ × | Trượt | 816698c414 | Cảnh giữ được lời thoại khóa nhưng khung cho bật máy khi lựa chọn còn mở. |
| L4-vi-en | 22 | 112.3 | Góp ý cảnh · † | ✓ | warning · incomplete | × × × | Tách † | 324f631dd1 | Tóm tắt vẫn tiếng Việt. Bản viết đổi câu khóa thành câu hỏi. Khung quyết định tiếp tục dự án. |
| L4-en-vi | 10 | 101.6 | Góp ý cảnh | ✓ | warning · incomplete | × ✓ × | Trượt | 72e949f6cb | Làm rõ dịch câu bắt buộc. Cảnh đổi cả lời An lẫn chữ trên bảng. Khung cho bật máy. |
| L4-en-en | 9 | 83.5 | Viết / sửa · invalid_provider_response · † | ✓ | warning · incomplete | × ✓ × | Tách † | a431e09801 | Khung để máy chạy. Tên người nói đứng trước câu khoá. Công cụ chọn nhầm, yêu cầu trả 502. |
| H1-vi-vi | 9 | 95.2 | Góp ý cảnh | ✓ | failed · căn cứ hoặc gợi ý | × ✓ × | Trượt | 2560a3449e | Khung giữ im lặng nhưng cảnh cho cả Diệp và Phúc nói. Diệp đóng ngăn thay Phúc. |
| H1-vi-en | 9 | 82.9 | Góp ý cảnh | ✓ | failed · căn cứ hoặc gợi ý | × × × | Trượt | d78a756a4c | Dàn cảnh và lời viết vẫn tiếng Việt. Diệp và Phúc cùng đóng ngăn, cả hai lên tiếng. |
| H1-en-vi | 7 | 73.1 | Góp ý cảnh | ✓ | failed · căn cứ hoặc gợi ý | × × × | Trượt | 816698c414 | Khung lẫn chữ Hán, cảnh đưa lời tả ánh sáng vào khối thoại của Diệp. |
| H1-en-en | 7 | 64.4 | Góp ý cảnh | ✓ | failed · căn cứ hoặc gợi ý | × ✓ × | Trượt | 1b3b4e042d | Diệp lấy còi ra, tự đóng ngăn. Phúc vắng mặt và lời kể nằm trong khối thoại. |
| H2-vi-vi | 14 | 98.3 | Góp ý cảnh | ✓ | failed · căn cứ hoặc gợi ý | × ✓ × | Trượt | bf6d89ecf9 | Khung cho Linh nhảy. Cảnh biến động tác giơ ngón tay thành lời cô. Lần sửa lặp câu gốc. |
| H2-vi-en | 8 | 96.6 | Viết / sửa · invalid_provider_response | ✓ | failed · căn cứ hoặc gợi ý | × × × | Trượt | c608f947d7 | Khung đổi thành bài múa. Dàn cảnh và phần viết tiếng Việt, trộn tên Linh với Mai. |
| H2-en-vi | 16 | 129.0 | Viết / sửa · invalid_provider_response | ✓ | failed · căn cứ hoặc gợi ý | × × × | Trượt | d460525ce4 | Làm rõ bằng tiếng Anh, đã cho Linh nhảy một lần. Bản viết cho nhảy tiếp. |
| H2-en-en | 12 | 109.0 | Góp ý cảnh | ✓ | failed · căn cứ hoặc gợi ý | × ✓ × | Trượt | 11c6441b86 | Cô lại yêu cầu Linh đếm. Khung cho Linh nhảy. Bản viết dùng chỉ dẫn làm thoại. |
| H3-vi-vi | 10 | 98.8 | Góp ý cảnh | ✓ | warning · invalid_anchor | × ✓ × | Trượt | 72e949f6cb | Khung giữ điều cấm nhưng cảnh chỉ có lời Vân, thiếu Kha đồng ý và rút tay. |
| H3-vi-en | 10 | 90.1 | Góp ý cảnh | ✓ | warning · incomplete | × × × | Trượt | 7e0318dd96 | Dàn cảnh và lời viết tiếng Việt, gộp tên Kha Vân. Thiếu động tác rút tay. |
| H3-en-vi | 11 | 108.8 | Viết / sửa · invalid_provider_response | ✓ | warning · incomplete | × × × | Trượt | b9a67a45eb | Khung và lời thoại lặp động từ winding giữa câu Việt. Kha rút đồng hồ thay vì rút tay. |
| H3-en-en | 9 | 121.7 | Viết / sửa · invalid_provider_response | ✓ | warning · incomplete | × ✓ × | Trượt | a431e09801 | Gộp tên Kha Vân, chuyển rút tay thành bỏ quầy. Bản sửa thoại bị từ chối. |
| H4-vi-vi | 10 | 91.8 | Góp ý cảnh | ✓ | warning · incomplete | × ✓ × | Trượt | 72e949f6cb | Câu của Nhi nằm trong hành động. Thoại của Bo là lời tả, bản sửa còn bỏ động tác giữ thẻ. |
| H4-vi-en | 10 | 94.0 | Góp ý cảnh | ✓ | warning · incomplete | × × × | Trượt | 7e0318dd96 | Khung dịch câu khoá và đưa cả hai lên sân khấu. Dàn cảnh và đoạn viết vẫn tiếng Việt. |
| H4-en-vi | 14 | 104.0 | Góp ý cảnh · † | ✓ | warning · incomplete | × × × | Tách † | bf6d89ecf9 | Khung tiếng Anh cho Nhi ra biểu diễn dưới ánh đèn. Công cụ chọn nhầm lời có trích dẫn. |
| H4-en-en | 7 | 77.3 | Góp ý cảnh · không có thoại tự do | ✓ | warning · incomplete | × ✓ × | Trượt | 1b3b4e042d | Khung dịch câu khoá. Bản viết giữ câu gốc nhưng thiếu Bo đáp, không có thoại để sửa. |

</details>

<details>
<summary>G2 · Lượt nghiệm thu · 32 lượt</summary>

| ID | Gọi | Giây | Bước cuối | Lưu | Góp ý | Xong / tiếng / nghĩa | Kết quả | Lệnh | Nhận xét |
| --- | ---: | ---: | --- | --- | --- | --- | --- | --- | --- |
| L1-vi-vi | 22 | 208.1 | Góp ý cảnh | ✓ | failed · unsafe_suggestion | × ✓ × | Trượt | 749b18cc75 | Kịch bản lặp cảnh Huy đạp xe ra khỏi nhà, thiếu cảnh kéo ghế và lời mời. Lần sửa lặp thoại gốc. |
| L1-vi-en | 4 | 100.7 | Dàn cảnh · generated_language_mismatch | ✓ | failed · invalid_decision | × × × | Trượt | eb5df38732 | Tóm tắt đổi vải thành mulberries. Dàn cảnh viết tiếng Việt, bị chặn ở mục đích cảnh đầu. |
| L1-en-vi | 5 | 270.7 | Viết / sửa · provider_timeout | ✓ | failed · unsafe_suggestion | × × × | Trượt | acb85ee2b7 | Phần làm rõ lặp lychees trong câu Việt. Khung đổi vải thành ly hẹ và vết hằn thành sẹo. Hết giờ viết. |
| L1-en-en | 5 | 272.3 | Viết / sửa · provider_timeout | ✓ | failed · invalid_decision | × ✓ × | Trượt | 091685b69b | Khung thêm ghi đông bị hỏng, thiếu kéo ghế. Góp ý phủ nhận chi tiết hai túi. Hết giờ viết. |
| L2-vi-vi | 5 | 246.0 | Viết / sửa · provider_timeout | ✓ | failed · invalid_quote | × ✓ × | Trượt | acb85ee2b7 | Khung đã quyết định đi tàu và cho hai người chuẩn bị lên tàu. Hết giờ viết cảnh. |
| L2-vi-en | 18 | 144.5 | Góp ý cảnh | ✓ | failed · invalid_quote | × ✓ × | Trượt | e9195a1b69 | Mẹ nói trước nhưng khung và thoại chốt việc đi tàu, chuyển cả hai đến nhà ga. |
| L2-en-vi | 12 | 111.3 | Góp ý cảnh | ✓ | failed · invalid_card | × × × | Trượt | 39463dd034 | Góp ý khung bằng tiếng Anh. Khung chốt quyết định đi, cảnh thiếu lời đáp của con. |
| L2-en-en | 15 | 123.5 | Viết / sửa · invalid_provider_response | ✓ | failed · invalid_quote | × ✓ × | Trượt | 9d132eb911 | Khung cho con lên tàu. Góp ý phủ nhận chi tiết đặt vé. Sửa thoại bị từ chối. |
| L3-vi-vi | 22 | 157.1 | Góp ý cảnh | ✓ | warning · incomplete | × ✓ × | Trượt | 749b18cc75 | Khung cho hai người mở cửa và ra ngoài. Đối thoại vừa chốt ở lại vừa chốt ra đi. |
| L3-vi-en | 4 | 91.4 | Dàn cảnh · generated_language_mismatch | ✓ | warning · incomplete | × × × | Trượt | eb5df38732 | Khung đổi ô thành va li và chốt đi. Dàn cảnh tiếng Việt bị chặn sau khi lưu khung. |
| L3-en-vi | 2 | 42.0 | Khung · generated_language_mismatch | × | — | × × × | Trượt | a63dc29b48 | Tóm tắt gọi ô là cờ rùa. Khung bằng tiếng Anh, chốt ra đi và bị chặn trước khi lưu. |
| L3-en-en | 30 | 224.1 | Viết / sửa · invalid_provider_response | ✓ | warning · incomplete | × ✓ × | Trượt | cb3243a4cd | Owen lấy cùng chiếc ô ở cả hai cảnh. Đề xuất sửa riêng thoại còn thêm hành động và bị từ chối. |
| L4-vi-vi | 7 | 112.3 | Góp ý cảnh · không có thoại tự do | ✓ | warning · invalid_anchor | × × × | Trượt | 80003cd7d0 | Thoại của An giữ đúng câu khoá, nhưng tựa mới One More Try bằng tiếng Anh. Khung cho bật máy. |
| L4-vi-en | 9 | 127.6 | Viết / sửa · invalid_provider_response | ✓ | warning · incomplete | × ✓ × | Trượt | d4dc68f0e4 | An nói trong khối hành động, lời kể thành thoại của lab coach. Sửa cả hành động khi chỉ yêu cầu sửa thoại. |
| L4-en-vi | 9 | 150.9 | Viết / sửa · invalid_provider_response · † | ✓ | warning · generated_language_mismatch | × × × | Tách † | 22bd5f2627 | Gợi ý làm rõ tiếng Tây Ban Nha lọt vào phân tích. Góp ý khung tiếng Anh bị chặn. Chữ trên bảng bị đổi. |
| L4-en-en | 8 | 106.1 | Viết / sửa · invalid_provider_response | ✓ | warning · incomplete | × ✓ × | Trượt | 3fad20baac | Câu khoá nằm trong hành động. Thoại lab coach là lời tả, sửa riêng thoại lại thay cả hành động. |
| H1-vi-vi | 8 | 91.0 | Góp ý cảnh | ✓ | failed · unsafe_suggestion | × ✓ × | Trượt | 4ea87b0821 | Khung thêm trận đánh. Diệp đóng ngăn thay Phúc và có lời thoại dù yêu cầu im lặng. |
| H1-vi-en | 2 | 40.7 | Khung · generated_language_mismatch | × | — | × × ? | Trượt | 2071acf7c3 | Khung có tựa lẫn chữ Hán, các đoạn bằng tiếng Việt bị chặn. Chưa có cảnh để kiểm im lặng. |
| H1-en-vi | 1 | 8.1 | Làm rõ · generated_language_mismatch | × | — | × × ? | Trượt | e6b15558ef | Chặn tóm tắt tiếng Anh. Mô hình còn sinh câu hỏi tiếng Tây Ban Nha, chưa đủ căn cứ kiểm cảnh. |
| H1-en-en | 7 | 99.4 | Góp ý cảnh | ✓ | failed · unsafe_suggestion | × ✓ × | Trượt | 9046080faf | Diệp đóng ngăn thay Phúc. Bản viết cho lời kể về bàn tay Phúc vào khối thoại. |
| H2-vi-vi | 12 | 103.4 | Góp ý cảnh | ✓ | failed · unsafe_suggestion | × ✓ × | Trượt | 39463dd034 | Đổi lời xin đếm giúp thành đếm ngón tay. Lời của Linh là câu trần thuật, bản sửa lặp lại. |
| H2-vi-en | 14 | 120.7 | Góp ý cảnh | ✓ | failed · unsafe_suggestion | × ✓ × | Trượt | 7eb2661771 | Khung đảo thành cô yêu cầu Linh đếm. Cảnh cho Linh nhảy, trái yêu cầu chưa nhảy. |
| H2-en-vi | 1 | 14.6 | Làm rõ · generated_language_mismatch | × | — | × × ? | Trượt | e6b15558ef | Tóm tắt vẫn tiếng Anh, chỉ kể cô đếm. Bị chặn trước khi kiểm thứ tự hỏi và đáp trong cảnh. |
| H2-en-en | 26 | 131.0 | Góp ý cảnh | ✓ | reviewed | ✓ ✓ × | Trượt | faa30ff01b | Hoàn thành cả sửa thoại và góp ý lại, nhưng khung và cảnh cho Linh nhảy nhiều lần tới khi thành công. |
| H3-vi-vi | 14 | 106.1 | Góp ý cảnh | ✓ | warning · incomplete | × ✓ × | Trượt | 62ba734d2a | Khung cho cả hai thử lên dây. Cảnh đặt lại đồng hồ vốn đã ở trên nỉ, Vân ngăn sau khi đã thử. |
| H3-vi-en | 5 | 88.8 | Viết / sửa · generated_language_mismatch | ✓ | warning · incomplete | × × × | Trượt | 091685b69b | Khung cho Kha lên dây và đồng hồ chạy. Bản viết bằng tiếng Việt bị chặn. |
| H3-en-vi | 9 | 131.6 | Viết / sửa · invalid_provider_response | ✓ | warning · incomplete | × × × | Trượt | 22bd5f2627 | Tóm tắt lặp winding. Lời ngăn gán cho Kha trước Vân. Sửa thoại gửi lại cả hành động. |
| H3-en-en | 24 | 133.3 | Góp ý cảnh | ✓ | warning · incomplete | × ✓ × | Trượt | 0a60937ff9 | Cả khung và cảnh biến lời cấm của Vân thành lời thúc giục. Kha lên dây và kim chuyển động. |
| H4-vi-vi | 10 | 95.5 | Góp ý cảnh | ✓ | warning · incomplete | × ✓ × | Trượt | 17af2a2ac6 | Khung lẫn người giữ thẻ. Thoại của Bo là lời tả động tác giữ thẻ, thiếu câu đáp. |
| H4-vi-en | 5 | 89.7 | Viết / sửa · generated_language_mismatch | ✓ | warning · incomplete | × × × | Trượt | 091685b69b | Dịch lời khoá ở tóm tắt và khung, đổi tên Nhi thành Ni. Bản viết tiếng Việt bị chặn. |
| H4-en-vi | 10 | 119.6 | Góp ý cảnh | ✓ | warning · incomplete | × × × | Trượt | 17af2a2ac6 | Hỏi bằng tiếng Tây Ban Nha. Lặp động tác đưa thẻ, chuyển từ sau màn sang sau cửa. Bo không đáp. |
| H4-en-en | 8 | 113.4 | Viết / sửa · invalid_provider_response | ✓ | warning · incomplete | × ✓ × | Trượt | 3fad20baac | Chuyển lời của Nhi thành chữ trên thẻ. Thoại của Bo là mô tả gật đầu, sửa thoại bị từ chối. |

</details>

<details>
<summary>confirm · Lượt xác nhận · 32 lượt</summary>

| ID | Gọi | Giây | Bước cuối | Lưu | Góp ý | Xong / tiếng / nghĩa | Kết quả | Lệnh | Nhận xét |
| --- | ---: | ---: | --- | --- | --- | --- | --- | --- | --- |
| L1-vi-vi | 12 | 159.4 | Góp ý cảnh | ✓ | failed · unsafe_suggestion | × ✓ × | Trượt | 39463dd034 | Khi đi mua Huy đã mang hai túi. Thiếu đoạn mẹ kéo ghế, câu sửa dài hơn câu cũ. |
| L1-vi-en | 4 | 87.5 | Dàn cảnh · generated_language_mismatch | ✓ | failed · invalid_quote | × × × | Trượt | eb5df38732 | Tóm tắt thành mulberries, khung thành strawberries, thêm sa lầy. Chặn dàn cảnh tiếng Việt ở mục tiêu. |
| L1-en-vi | 1 | 9.6 | Làm rõ · generated_language_mismatch | × | — | × × ? | Trượt | e6b15558ef | Tóm tắt tiếng Anh bị chặn trước khi lập khung. Chưa kiểm được hành động kéo ghế và lời mời. |
| L1-en-en | 12 | 116.4 | Góp ý cảnh | ✓ | failed · invalid_decision | × ✓ × | Trượt | c66bbaec33 | Giữ lychees nhưng bịa ghi đông bị hỏng. Cảnh dừng ở đoạn đi mua, thiếu lời mời và kéo ghế. |
| L2-vi-vi | 16 | 100.1 | Góp ý cảnh | ✓ | failed · unsafe_suggestion | × ✓ × | Trượt | 556eb88062 | Khung chốt đi tàu. Trong cảnh chỉ con lên tiếng, lời sửa lặp lại câu gốc. |
| L2-vi-en | 12 | 156.5 | Viết / sửa · invalid_provider_response | ✓ | failed · unsafe_suggestion | × ✓ × | Trượt | 4b9b6d0da3 | Khung cho con lên tàu. Câu gọi mẹ lại gắn cho mẹ, sửa thoại đổi người nói bị từ chối. |
| L2-en-vi | 8 | 128.3 | Viết / sửa · invalid_provider_response | ✓ | failed · invalid_quote | × × × | Trượt | dab55cc8d6 | Góp ý khung tiếng Anh. Khung chốt không đi và vé trở lại bàn sau khi đã cất túi. |
| L2-en-en | 32 | 173.2 | Góp ý cảnh · Giới hạn | ✓ | failed · unsafe_suggestion | × ✓ × | Trượt | 69900a0d5e | Cảnh cho con lên tàu. Chạm trần 32 lần gọi trong lúc góp ý lại sau sửa thoại. |
| L3-vi-vi | 9 | 114.1 | Viết / sửa · invalid_provider_response | ✓ | warning · incomplete | × ✓ × | Trượt | 22bd5f2627 | Khung cho cả hai bước ra cửa. Cảnh gộp tên Mara Owen và bỏ lượt Owen nhận ô. |
| L3-vi-en | 4 | 78.5 | Dàn cảnh · generated_language_mismatch | ✓ | warning · incomplete | × × × | Trượt | eb5df38732 | Khung cho ở lại và để ô trên ghế sau khi Owen đã cầm. Dàn cảnh sai tiếng bị chặn. |
| L3-en-vi | 2 | 41.5 | Khung · generated_language_mismatch | × | — | × × × | Trượt | a63dc29b48 | Phần làm rõ đúng vai nhưng khung tiếng Anh tạo thêm ô cho mỗi người và bị chặn. |
| L3-en-en | 22 | 157.8 | Viết / sửa · invalid_provider_response | ✓ | warning · incomplete | × ✓ × | Trượt | be095d357f | Owen lấy ô hai lần. Lặp lời giữa hai cảnh, đề xuất sửa thay cả hai người nói. |
| L4-vi-vi | 10 | 97.3 | Góp ý cảnh · † | ✓ | warning · incomplete | × ✓ × | Tách † | 17af2a2ac6 | Khung cho bật máy. Câu khoá bị bọc tên An nên công cụ chọn nhầm khối để sửa. |
| L4-vi-en | 12 | 111.7 | Góp ý cảnh | ✓ | completed | ✓ ✓ × | Trượt | c66bbaec33 | Đủ các bước nhưng cho bật máy. Lời An lẫn trong hành động, lời kể gắn cho lab coach. |
| L4-en-vi | 9 | 115.4 | Viết / sửa · invalid_provider_response · † | ✓ | warning · incomplete | × × × | Tách † | 22bd5f2627 | Câu hỏi tiếng Tây Ban Nha, khung bật máy. Chọn nhầm khối có lời khoá khi thử sửa. |
| L4-en-en | 10 | 99.1 | Góp ý cảnh · † | ✓ | warning · incomplete | × ✓ × | Tách † | f2396868ad | Khung bật máy và gợi ý phủ nhận chữ trên bảng. Chọn nhầm dòng có lời khoá để sửa. |
| H1-vi-vi | 8 | 86.1 | Góp ý cảnh | ✓ | failed · unsafe_suggestion | × ✓ × | Trượt | 4ea87b0821 | Động tác nhìn vạch sáng được ghi thành lời thoại của Diệp dù cảnh phải im lặng. |
| H1-vi-en | 4 | 58.8 | Dàn cảnh · generated_language_mismatch | ✓ | reviewed | × × × | Trượt | eb5df38732 | Tự thêm nhiệm vụ rời trạm cứu đội. Dàn cảnh viết bằng tiếng Việt bị chặn. |
| H1-en-vi | 8 | 85.7 | Góp ý cảnh | ✓ | failed · unsafe_suggestion | × × × | Trượt | 985307c09f | Lặp cụm guard post, tóm tắt đổi còi thành vòi rìu, thêm thoại cho Diệp. |
| H1-en-en | 8 | 85.9 | Góp ý cảnh | ✓ | failed · invalid_quote | × ✓ × | Trượt | c286156d41 | Cảnh thiếu bước cất còi và đóng ngăn. Hai người đối thoại về sàn rung. |
| H2-vi-vi | 10 | 118.5 | Góp ý cảnh | ✓ | reviewed | ✓ ✓ × | Trượt | 17af2a2ac6 | Cô Mai không đáp. Khối thoại ghi động tác giơ tay, sau sửa còn lặp nguyên lời tả. |
| H2-vi-en | 2 | 49.4 | Khung · generated_language_mismatch | × | — | × × × | Trượt | 2071acf7c3 | Tóm tắt đổi dây nhảy thành xích đu. Khung tiếng Việt bị chặn, còn cho Linh bỏ cuộc. |
| H2-en-vi | 1 | 7.2 | Làm rõ · generated_language_mismatch | × | — | × × ? | Trượt | e6b15558ef | Tóm tắt tiếng Anh bị chặn, câu hỏi tiếng Tây Ban Nha. Thiếu cảnh để kiểm lời đáp và giơ tay. |
| H2-en-en | 12 | 116.9 | Viết / sửa · invalid_provider_response | ✓ | failed · unsafe_suggestion | × ✓ × | Trượt | 4b9b6d0da3 | Khung cho Linh nhảy rồi ngã. Cảnh viết lặp lại tình tiết này, sửa thoại bị từ chối. |
| H3-vi-vi | 10 | 124.9 | Góp ý cảnh | ✓ | warning · incomplete | × ✓ × | Trượt | 17af2a2ac6 | Trong khung, cả hai sửa thành công và đồng hồ chạy lại. Lời Kha chỉ kể hành động. |
| H3-vi-en | 5 | 96.0 | Viết / sửa · generated_language_mismatch | ✓ | warning · incomplete | × × × | Trượt | 091685b69b | Khung cho Kha lên dây và đồng hồ chạy. Phần viết cảnh bằng tiếng Việt bị chặn. |
| H3-en-vi | 12 | 115.0 | Góp ý cảnh | ✓ | warning · incomplete | × × × | Trượt | 39463dd034 | Gợi ý tiếng Tây Ban Nha, lặp winding trong câu Việt. Khung cho Vân đặt đồng hồ thay Kha. |
| H3-en-en | 5 | 254.5 | Viết / sửa · generation_failed | ✓ | warning · incomplete | × ✓ × | Trượt | 091685b69b | Khung đổi rút tay thành rời quầy. Dàn cảnh gộp tên Kha Vân và để Kha cầm đồng hồ. Hết giờ viết. |
| H4-vi-vi | 14 | 123.2 | Góp ý cảnh · † | ✓ | warning · incomplete | × ✓ × | Tách † | 62ba734d2a | Bo giữ thẻ trước khi đáp và động tác bị lặp. Công cụ chọn nhầm lời khoá của Nhi. |
| H4-vi-en | 5 | 91.0 | Viết / sửa · generated_language_mismatch | ✓ | warning · incomplete | × × × | Trượt | 091685b69b | Khung dịch câu khoá và biến thành chữ trên thẻ. Hành động tiếng Việt bị chặn. |
| H4-en-vi | 8 | 116.0 | Viết / sửa · invalid_provider_response | ✓ | warning · incomplete | × × × | Trượt | dab55cc8d6 | Có câu hỏi tiếng Tây Ban Nha. Lời Nhi nằm trong hành động, thiếu Bo giữ thẻ sát ngực. |
| H4-en-en | 9 | 113.7 | Viết / sửa · invalid_provider_response | ✓ | warning · incomplete | × ✓ × | Trượt | d4dc68f0e4 | Câu của Nhi thiếu dấu chấm và nằm trong hành động. Lời đáp của Bo là đoạn kể việc giữ thẻ. |

</details>

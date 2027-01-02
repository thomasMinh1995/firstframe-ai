# Nghiệm thu FirstFrame × Mực · G0–G8

<a id="g0-after-1019"></a>

## Sau #1019 · Chưa khóa SHA nghiệm thu

[#1019](https://github.com/thomasMinh1995/firstframe-ai/pull/1019) tại [`7268a1e83a5754c2c9e80a769e15a5c41b903af2`](https://github.com/thomasMinh1995/firstframe-ai/commit/7268a1e83a5754c2c9e80a769e15a5c41b903af2) đã qua [Checks](https://github.com/thomasMinh1995/firstframe-ai/actions/runs/53154808820), [Mobile](https://github.com/thomasMinh1995/firstframe-ai/actions/runs/53154808913) và [Staging](https://github.com/thomasMinh1995/firstframe-ai/actions/runs/53154808841). So với #1017 chỉ đổi 17 tệp Markdown. Giữ 83/83 ở #1017.

- [ ] **G0** · Điền [phiếu trước lô](../verify-story-to-pdf-p0/next-p0.md#g0-candidate) cho ứng viên `7268a1e8`. Xác minh SHA của hai image, hai cờ tắt trên từng backend và [nối nháp cùng v7](../verify-story-to-pdf-p0/next-p0.md#g0-v7-cross-sha). Chờ lịch riêng, quota và quyền chạy 4+2. Chưa có trace sáu ca mới.
- [ ] **G1** · Tách [biên bản P40](../import-screenplay-pdf/acceptance.md#g1-p40-ae) khỏi [đề xuất P41–P43](../import-screenplay-pdf/checklist.md#g1-p41-p43). Vẫn cần hai lượt cùng SHA và PDF1–PDF6. PDF2 giữ F1 ≥ 98% từng phim, ghi precision và recall riêng. PDF3 thiếu phim dài VI và EN độc lập có hai người chấm và phân xử.

<a id="g0-after-1010"></a>

## Bằng chứng sau #1010

| Bản | Triển khai | Phạm vi bằng chứng |
|---|---|---|
| #1012 · `3c1f4759` | [Staging đạt](https://github.com/thomasMinh1995/firstframe-ai/actions/runs/53132266836) | [17/17 ca](https://github.com/thomasMinh1995/firstframe-ai/pull/1012) về thứ tự, thẻ và nhịp diễn |
| #1010 · `e59dc39d` | [Staging đạt](https://github.com/thomasMinh1995/firstframe-ai/actions/runs/53146049956) | [Checks](https://github.com/thomasMinh1995/firstframe-ai/actions/runs/53146049967) và [Mobile](https://github.com/thomasMinh1995/firstframe-ai/actions/runs/53146049969) đạt. Giữ cấu hình #1012 |
| #1015 · `6e60e478` | [Staging đạt](https://github.com/thomasMinh1995/firstframe-ai/actions/runs/53148190386) | [17/17 ca](https://github.com/thomasMinh1995/firstframe-ai/pull/1015) về hành động, chữ Việt, lời khóa và thời lượng. Ghi riêng [T3](../muc-adaptive-guidance/plan.md#g8-t3-scroll) |
| #1014 · `e7649486` | [Staging đạt](https://github.com/thomasMinh1995/firstframe-ai/actions/runs/53149267967) | [18/18 ca](../shared-task-parent/plan.md) nhận diện nhân vật trong hành động chung |
| #1017 · `57e4ead3` | [Checks](https://github.com/thomasMinh1995/firstframe-ai/actions/runs/53151319911) và [Mobile](https://github.com/thomasMinh1995/firstframe-ai/actions/runs/53151319791) đạt. [Staging đạt](https://github.com/thomasMinh1995/firstframe-ai/actions/runs/53151319841) | [24/24 ca](../partial-address-clarification/plan.md) về chứng cứ một phần và giữ câu kết |

**Kiểm lại tại máy** · Trên `57e4ead3`, [bốn bộ trên và bảy ca cấu hình cũ](pr-9-body.md) đạt 83/83 trong 38,92 giây với Python 3.13, SQLite tạm và provider giả. Đây là một lượt chạy lại. Không cộng các kết quả theo PR vào 83 ca.

- [ ] **Trước lô** · Xác minh [cấu hình và nháp hai chiều](../verify-story-to-pdf-p0/next-p0.md#g0-versions). Ghi v5/v55, v6/v56 hoặc v7/v57 theo bản. Kiểm riêng cả thay đổi prompt khi policy giữ nguyên.
- [ ] **Trên từng phim** · Áp dụng [đối chứng hành vi](../verify-story-to-pdf-p0/next-p0.md#g0-behavior-v7). Tách câu hỏi `uncertain` khỏi PASS và lỗi chặn. Đo trên nội dung được giữ lại. Báo riêng thời lượng ước tính và kết quả đọc diễn có bấm giờ.
- [ ] **Quyết định** · 6/6 phim v1, 58/58 mốc, 13/13 điểm dừng, 6/6 trong 120–180 giây sau lọc. Giữ các điều kiện A/B, Critic, PDF, trace và chất lượng theo [mục 4](../verify-story-to-pdf-p0/next-p0.md#g0-batch). Tối đa 16 lượt mỗi ca gồm retry và 96 lượt miễn phí cả lô. Chưa có lô mới.

**[Kết quả 31/12/2026](g0-g1-96d16c6f.md)** · G0 và G1 chưa đạt. Đo chính trên `96d16c6f` (#948), kiểm lại riêng G0 trên `393bb018` (#949). [#953](../verify-story-to-pdf-p0/pr-14-body.md) và [P36–P37](../import-screenplay-pdf/p35-p37.md#g1-p37) đã vào dev sau lần đo. Giữ riêng số liệu từng mốc.

**Lịch sử sau #998** · [Staging](https://github.com/thomasMinh1995/firstframe-ai/actions/runs/53128922554) đã đạt tại `67ae4417`. Còn thiếu bằng chứng vận hành trên phiên nghiệm thu G0, hai lượt G1 cùng SHA và ba hành trình trước G8a.

**G0 · 01/01/2027** · [Ca 06 sau #962](../verify-story-to-pdf-p0/pr-15-body.md) dừng trước khi gửi `outline_cut_review`. Chưa chấm Writer hoặc PDF. [Phiếu chọn bản G0](../verify-story-to-pdf-p0/next-p0.md#g0-candidate) áp dụng cho cả sáu ca. Ghi SHA thực chạy, hai image, ba phiên bản chính sách và phiên bản Writer. [Phiếu kiểm hai cờ backend](../verify-story-to-pdf-p0/next-p0.md#g0-backend-flags) của #970 còn thiếu bằng chứng trước và sau lô.

| Phạm vi | Bằng chứng | Phần còn mở |
|---|---|---|
| [G0 · Critic #356](../verify-story-to-pdf-p0/next-p0.md#g0-critic-971-972) | #971 chặn suy diễn xưng hô. #972 sửa cách hiển thị mã thẻ ca 06. | Phân xử đúng người nói và kiểm hành động đã có ở đoạn liền kề. Ghi riêng ID và phiên bản, nghĩa, nhãn và nội dung hiển thị. Giữ #969 mở tới khi đánh giá độc lập. |
| [G0 · #999 và #1004](../verify-story-to-pdf-p0/next-p0.md#g0-repair-1003) | #999 kiểm lời cuối và căn cứ xưng hô. #1004 kiểm nguồn từng PASS. | Chấm góp ý mới. Giữ Semantic Review tắt trong G0. Đo chặn nhầm, bỏ lọt và chi phí riêng. |
| [G0 · Chính sách sửa #803](../verify-story-to-pdf-p0/next-p0.md#g0-repair-975) | `36/2/2` tại #972. `36/2/3` sau #975. #995 dùng `36/2/4` tại `bb5d6293`. #1003 dùng `36/2/5` và Writer v55. [#1012 dùng `36/2/6`, #1015 dùng `36/2/7`](../verify-story-to-pdf-p0/next-p0.md#g0-versions). | [Nháp v3/v4](../verify-story-to-pdf-p0/next-p0.md#g0-repair-995) và [v4/v5](../verify-story-to-pdf-p0/next-p0.md#g0-repair-1003). Xác minh hai image, hai cờ và chính sách lượt mới. Kiểm đọc và chặn nối hai chiều. |
| [G0 · Scene Craft #979](../verify-story-to-pdf-p0/next-p0.md#g0-scene-craft) | Bảy tệp prompt thay đổi từ #972 đến #988. #991 đạt 60/60 ca giả lập. | Tách ca cùng chính sách nhưng khác prompt khỏi đổi v2 → v3, v3 → v4 và v4 → v5. Kiểm chủ thể, hành động, thoại, khoảng lặng và điểm dừng trên từng cấu hình. |
| [G0 · Ca 06 #356 và #725](../verify-story-to-pdf-p0/next-p0.md#g0-critic-995) | [Mục 18](../verify-story-to-pdf-p0/pr-17-body.md) đã vào dev. Phát lại và chấm đầu ra mới là hai phép kiểm riêng. | Chấm riêng câu hỏi của Critic, thứ tự thao tác, Writer và PDF. Chưa có đầu ra mới. |
| [G0 · Cờ backend](../verify-story-to-pdf-p0/next-p0.md#g0-backend-flags) | Chưa xác minh trên staging. Ghi riêng trạng thái rà yêu cầu và tự nối 503 theo từng backend | Cả hai phải tắt. Nếu chỉ có GET, thiếu quyền hoặc kết quả lệch thì dừng. Kiểm lại khi thay bản và sau lô |
| [G0](g0-g1-96d16c6f.md#g0) | Khớp 6/6 đầu vào mỗi SHA. #704 giữ 12/12 đúng và loại 32/32 sai. BK-07 chính 7/7 mỗi lượt, mở rộng 4/4 nội dung và 3/4 nhãn | `gate-question` vẫn lệch nhãn. Chưa chạy Gemini, chưa chấm #353, #725 và góp ý mới #356 |
| [PDF1–PDF2](g0-g1-96d16c6f.md#g1) | 24 PDF P01, 52 lượt giao diện. Mẫu dài VI, EN và MIX khớp 115/115, 115/115 và 65/65 cảnh. Precision, recall, F1 cảnh đều 100% từng mẫu | Chưa có kết quả độc lập theo từng phim |
| PDF3 | Chưa đủ bằng chứng | Cần một phim dài VI và một EN độc lập, hai người chấm và phân xử. Từng phim ≤ 10% lượt thoại chuẩn cần xem trước thao tác |
| PDF4 | Lưu 24 bản nhập v1. Ba mẫu dài đúng v1 và bản sửa sau hai lần gián đoạn. MIX-2 staging đến trước tạo | Hai lượt trên cùng SHA staging, kiểm lại P29–P31, an toàn P32 và hồi quy P33–P38 |
| PDF5 | Ba lần đo gián đoạn. Chưa có p95 hợp lệ | Kiểm thời điểm hiện nút dừng, đo lại trên máy chuẩn 8 GiB và điện thoại thật |
| PDF6 | Proxy tại máy trả 422, 422, 413 quanh 8 MiB. 24 ca nhập văn bản khớp | 413 đăng nhập staging, kiểm khôi phục và xác nhận đầy đủ A1–A9 trên SHA nghiệm thu |

[Master Plan G0–G8](plan.md) · Mốc 31/12/2026, [dev a28ed08c](https://github.com/thomasMinh1995/firstframe-ai/commit/a28ed08c4f4a4ab9110e8fcb08dfc9e52bd24241). P01–P24, [P26 #920](https://github.com/thomasMinh1995/firstframe-ai/pull/920) và [P25 #921](https://github.com/thomasMinh1995/firstframe-ai/pull/921) đã tích hợp. [P27 #923](https://github.com/thomasMinh1995/firstframe-ai/pull/923) đã vào dev. [#926](https://github.com/thomasMinh1995/firstframe-ai/pull/926) đã vào [dev e13d91c3](https://github.com/thomasMinh1995/firstframe-ai/commit/e13d91c3fd4547146e8d90837d1908917beb68dd). [Staging #926](https://github.com/thomasMinh1995/firstframe-ai/actions/runs/52894399446/job/163754596786) thành công. P30 và P31 đã lên staging qua [#928](https://github.com/thomasMinh1995/firstframe-ai/pull/928) và [#930](https://github.com/thomasMinh1995/firstframe-ai/pull/930). #894 còn mở. G1 chưa đạt. P32 ([#932](https://github.com/thomasMinh1995/firstframe-ai/pull/932)) đã vào [dev cdb03310](https://github.com/thomasMinh1995/firstframe-ai/commit/cdb033107b21cbccf2e0ec253fc9964b39dc8d5d). Staging #932 đã triển khai thành công. P34 · [#939](https://github.com/thomasMinh1995/firstframe-ai/pull/939) đã vào [dev a28ed08c](https://github.com/thomasMinh1995/firstframe-ai/commit/a28ed08c4f4a4ab9110e8fcb08dfc9e52bd24241). Checks, Mobile và [staging #939](https://github.com/thomasMinh1995/firstframe-ai/actions/runs/52936619664) đều đạt. Còn kiểm trực tiếp trên bản nghiệm thu. Chưa chạy ma trận AI mới. PDF2 cảnh đã chốt. Các đề xuất còn lại cần chốt trước khi mở tập đo. Giữ nguyên điều kiện từng issue và [phiếu P0](../verify-story-to-pdf-p0/plan.md). Một lỗi mất dữ liệu, sai người, sai nguồn hay lộ bí mật đã khóa đủ để dừng phần liên quan.

**G0 chưa đạt** — [Khôi phục dung lượng sau #919](../verify-story-to-pdf-p0/readiness-af167c68.md) và [staging #920](https://github.com/thomasMinh1995/firstframe-ai/actions/runs/52720594613/job/163165872674) thành công. Hai lượt [thăm dò](../verify-story-to-pdf-p0/gemini-probes-af167c68.md) trả HTTP 200, chỉ 1/2 đạt dẫn chứng. Dự án có thêm 503. [#922](https://github.com/thomasMinh1995/firstframe-ai/pull/922) đạt 274/274 ca theo [biên bản ngoại tuyến](https://github.com/thomasMinh1995/firstframe-ai/blob/0029bc3e532f3104497fc58daa9cb39666d2f747/docs/plans/verify-story-to-pdf-p0/pr-7-body.md). Trên `0029bc3e`, [ca 02](../verify-story-to-pdf-p0/next-p0.md#case02-922) trượt v1 dù PDF đúng bản chọn. [#924](https://github.com/thomasMinh1995/firstframe-ai/pull/924) đã vào dev và [staging #924](https://github.com/thomasMinh1995/firstframe-ai/actions/runs/52786362143/job/163389061417) thành công. Trong [ca 02 trên #924](../verify-story-to-pdf-p0/next-p0.md#case02-924), 9/9 lượt khớp trace, PDF khớp 16/16 khối. Critic báo `invalid_quote`, v1 vẫn trượt. [#925](https://github.com/thomasMinh1995/firstframe-ai/pull/925) đã vào dev và [staging #925](https://github.com/thomasMinh1995/firstframe-ai/actions/runs/52890651735/job/163742321620) thành công. Phát lại phản hồi cũ đã khớp cả hai nguồn. [Ca 02 riêng trên #925](../verify-story-to-pdf-p0/next-p0.md#case02-925) có góp ý bị chặn do `invalid_card` trước khi gặp 503. v1 thiếu `2/action-2` từ Story Plan, v1.1 đạt khi chấm lại. [#927](https://github.com/thomasMinh1995/firstframe-ai/pull/927) đã qua staging, đạt 77/77 kiểm thử và [6/6 lượt phát lại ngoại tuyến](../verify-story-to-pdf-p0/next-p0.md#critic-three-sources). Ca 02 trên `877663b7` gặp `invalid_card` do [thiếu liên kết phụ](../verify-story-to-pdf-p0/next-p0.md#critic-missing-source). [#929](https://github.com/thomasMinh1995/firstframe-ai/pull/929) đã qua staging. Còn kiểm góp ý mới. Ghi riêng kết quả triển khai, kiểm ngoại tuyến và [nghiệm thu sáu ca](../verify-story-to-pdf-p0/next-p0.md#g0-replay).

**Phục hồi sau 503** — Chuỗi [phục hồi 503](https://github.com/thomasMinh1995/firstframe-ai/blob/a28ed08c4f4a4ab9110e8fcb08dfc9e52bd24241/docs/plans/ai-reliability-recovery/plan.md#L58-L77) đã tích hợp đủ 5/5 bước qua [#933](https://github.com/thomasMinh1995/firstframe-ai/pull/933), [#935](https://github.com/thomasMinh1995/firstframe-ai/pull/935), [#936](https://github.com/thomasMinh1995/firstframe-ai/pull/936), [#937](https://github.com/thomasMinh1995/firstframe-ai/pull/937), [#938](https://github.com/thomasMinh1995/firstframe-ai/pull/938). Lượt [staging #938](https://github.com/thomasMinh1995/firstframe-ai/actions/runs/52932861506) đã thành công. Cờ `FIRSTFRAME_DRAFT_AUTO_RETRY` mặc định tắt. Đã đạt 8 ca PDF và 7 ca Chrome trong [kiểm thử cách ly](https://github.com/thomasMinh1995/firstframe-ai/blob/a28ed08c4f4a4ab9110e8fcb08dfc9e52bd24241/docs/testing/draft-503-recovery.md#L19-L40) với provider giả. Chưa có bằng chứng nghiệm thu Gemini thật. Giữ lô thử phục hồi riêng với sáu dự án G0 của #353, không cộng điểm hoặc dùng chung dự phòng 96 lượt.

## 1. Chuẩn bị dữ liệu và người chấm

| Bộ | Dùng cho | Cách ngăn sai lệch |
|---|---|---|
| 6 phim ngắn 4+2, 13 cảnh, 58 mốc | G0 và hồi quy sau thay đổi | Giữ manifest v1 và v1.1, A/B là hồi quy. Không đưa đáp án cho Writer. |
| 24 PDF P01, sáu ca P19, phim dài tổng hợp | Hồi quy G1 và G2, kiểm giới hạn | Giữ VI-1/2, EN-1/2, MIX-1/2 riêng với 24 mẫu cũ. Chỉ đưa PDF cho bộ đọc, giữ đáp án riêng. Thử VNI, Unicode, dòng trộn, lề, trang trống và đổi font. |
| Năm bản tham chiếu, 86–126 trang, tổng 554 trang | Chẩn đoán cục bộ nếu được phép | Đã xem nên không dùng làm kiểm cuối độc lập. Không dùng số cảnh do parser trả về làm đáp án. Khi chưa đủ quyền đánh dấu, để trống phần kiểm phim thật. |
| Ít nhất một phim dài VI và một EN được quyền thử, chưa dùng để sửa lỗi | P27 · chấm độc lập | Tách theo phim. Hai người gắn nhãn theo hình trang và phân xử trước khi xem dự đoán. Báo riêng phim trộn, ghi rõ khi chỉ có mẫu tổng hợp. Thiếu phim, quyền hoặc người chấm thì để mở phần đó. |
| 10 tình huống điện ảnh tự soạn mới | Thử G3–G6 | Hai chuyện khác nhau cho mỗi nhóm T1–T5, một ca hợp lệ dễ bị báo nhầm và một ca có mâu thuẫn thật. Mỗi chuyện có cảnh đích, đoạn đã khóa, đáp án, phương án hợp lệ và điều cấm. Tạo thêm bộ xác nhận riêng trước khi chốt ứng viên. |
| Bộ thời lượng #409 và hai ca mới #367 | Chỉ dùng đúng phép đo được giao | Kiểm biên nhận, không mở #367 cho thử ngữ cảnh, thử Claude hoặc chỉnh prompt. Sau lần mở, không tái dùng để xác nhận độc lập. |

Người phụ trách QA khóa định danh, phiên bản và mẫu số. Biên kịch đánh giá lựa chọn, hệ quả và giọng nói. Đạo diễn đánh giá hành động diễn được, nhịp cắt, diễn đọc và thông tin khán giả nhìn/nghe thấy. Hai người chấm độc lập, ẩn tên model, đảo thứ tự bản, lưu cả hai phiếu trước khi phân xử. Thiếu người chấm thì ghi đánh giá sơ bộ.

<a id="g1-after-merge"></a>
<a id="2-g1--nghiệm-thu-pdf-song-ngữ-theo-p19p34"></a>

## 2. G1 · Nghiệm thu PDF song ngữ theo P19–P38

**P1 đã tích hợp** · [P39 và P40](../import-screenplay-pdf/p38-p40.md#g1-p39-p40) có [hồi quy riêng](../import-screenplay-pdf/checklist.md#g1-p39-p40-check) trên bản chọn. A–E tại máy có 489 dòng cần duyệt và 30 chặn trước thao tác. Sau chín lựa chọn đầu phim và B1924 còn 479/20. Sau bốn cặp P40 còn 471/20, tám lần xác nhận giảm còn bốn. Giữ PDF3 theo lượt thoại chuẩn trước thao tác, từng phim độc lập.

- **Đã có** — [Kết quả P16–P17](https://github.com/thomasMinh1995/firstframe-ai/blob/9b0d8481658ec5514a9a9b8ecdf43ac6df2e2435/docs/plans/import-screenplay-pdf/acceptance.md) gồm 24 PDF tổng hợp, thử mở v1 trên phim mẫu 115 trang, phục hồi sau mất phản hồi và kiểm dữ liệu v2 khi tắt cờ. [P18](https://github.com/thomasMinh1995/firstframe-ai/blob/9b0d8481658ec5514a9a9b8ecdf43ac6df2e2435/docs/plans/import-screenplay-pdf/plan.md) ghi nhận 119 ca cấu hình local đạt, một ca bỏ qua. Chưa kết luận chất lượng thực tế hoặc nghiệm thu staging.
- **Bằng chứng mới** — [P19](../import-screenplay-pdf/p19-p28.md) đo nền trên sáu mẫu ngắn. Ở [P20–P21](https://github.com/thomasMinh1995/firstframe-ai/pull/914), 24/24 PDF tổng hợp cũ đã tạo được v1 trên SQLite QA. Với sáu mẫu mới, kiểm nghiêm ngặt chuyển từ 1/6 lên 2/6 đạt. Ở [P22](../import-screenplay-pdf/p19-p28.md#p22-results), sáu mẫu khớp vị trí cảnh. Khi đó chỉ hai mẫu MIX đạt kiểm nghiêm ngặt. [P24](../import-screenplay-pdf/p19-p28.md#p24-results) đạt 4/6 mẫu, gồm VI-1, EN-1, MIX-1 và MIX-2. VI-2 và EN-2 còn lỗi người nói. VI-1 và EN-1 đã lưu và mở lại trên SQLite tạm ở cả hai giao diện. Chưa lưu năm phim A–E. [P23](../import-screenplay-pdf/p19-p28.md#p23-results) khớp 6/6 mẫu ngắn, gồm VI-2 và EN-2. Năm phim A–E chỉ kiểm cục bộ đến màn duyệt. Không dùng kết quả mẫu ngắn để chốt P27.

| Đối chứng A–E · 554 trang | P19 | P20–P21 | P22 | P24 | P23 | P26 | P25 | Cách đọc |
|---|---:|---:|---:|---:|---:|---:|---:|---|
| Mốc đầu cảnh khớp vị trí | 412/708 | 707/708 | 708/708 | 708/708 | 708/708 | 708/708 | 708/708 | P22 đã xử lý cảnh thừa D trang 23 và mốc sót E trang 73. Chỉ đo mốc có tiền tố rõ, chưa xác minh phần ngoài tập tham khảo. |
| Dòng cần xem trước thao tác | 4.075 | 4.401 | 3.918 | 3.986 | 3.244 | 3.244 | 3.232 | P23 giảm 742 dòng so với P24. Riêng A và C tăng, D giữ 452 dòng. Chưa biết thời gian duyệt hết. Không quy đổi sang số lỗi hoặc số lượt thoại. |

<a id="p27-status"></a>
### P27 · Đối chiếu sau #923 ngày 30/12/2026

[Báo cáo P27](https://github.com/thomasMinh1995/firstframe-ai/blob/9feca6dc06e563d7e65327a0abdc911cc18b3c1a/docs/plans/import-screenplay-pdf/p27.md) ghi kết quả cục bộ của PR và lượt staging trước P27. Checks, mobile và [staging #923](https://github.com/thomasMinh1995/firstframe-ai/actions/runs/52783396059/job/163378836126) đã thành công ở `9feca6dc`. Sau triển khai đã kiểm 22 tệp trên `9feca6dc` và 4 ca đổi khổ trên `cb77229f`. Hai lỗi dưới đây chặn mở thử G1.

| Mục | Đã xác minh | Còn thiếu |
|---|---|---|
| PDF1–2 | Bộ tổng hợp ban đầu có CER 0%. Các tỷ lệ khớp cảnh, lượt, tên đạt 100% khi có mẫu số. A–E giữ 708 mốc tham khảo. | Hai phim dài VI và EN độc lập, hai người gắn nhãn, phân xử và chấm từng phim. |
| PDF3 | VI-2 cần xem 2/2 lượt, EN-1 1/1, P01 16/48. Đây là số liệu hồi quy, không chấm đạt hay trượt PDF3 bằng các mẫu này. A–E giữ 3.232 dòng trước thao tác, 1.597 sau tám lựa chọn, 30 vị trí chặn. | Đo trên từng phim dài độc lập, ghi cả lỗi ngoài cảnh báo. Không lấy 349/4.169 lượt do bộ đọc đề xuất thay mẫu số chuẩn. |
| PDF4 | Mở lại 3 dự án cũ, kiểm 295 trang, 4.130 dòng nguồn và 8.260 dòng trên 6 PDF xuất lại. | Đã hủy trước khi tạo mới. Cần kiểm tạo → sửa → mở lại → xuất cả hai bản trên cùng SHA staging khi được phép. |
| PDF5 | Trên M5 16 GiB, p95 cao nhất 904 ms tới duyệt, 42 ms nhảy cảnh, 39 ms dừng đọc. | Đo trên máy 8 GiB và điện thoại thật. |
| PDF6 | Đã kiểm phục hồi, A1–A9 trên bản sao và 413 cục bộ. Staging chưa đăng nhập trả 401. | Xác nhận 413 với phiên đăng nhập trên staging, đối chiếu cờ và SHA trước khi kết luận. |

**Đối chiếu trước và sau P31** · [Kết quả hồi quy tại máy](https://github.com/thomasMinh1995/firstframe-ai/blob/9af545cf3f6c0ceed5268a978b057b1083545f5b/docs/plans/import-screenplay-pdf/plan.md#L271-L294)

Số liệu P27 ở trên là mốc lịch sử. Hai lần đo dùng cùng bộ tệp. Các lượt thoại được tính trước khi người dùng thao tác.

| Chỉ số | Trước P31 (`f67ebf25`) | Sau P31 (`9af545cf`) |
|---|---:|---:|
| VI-2 · Lượt thoại cần xem / tổng lượt | 2/2 | 1/2 |
| EN-1 · Lượt thoại cần xem / tổng lượt | 1/1 | 0/1 |
| P01 · Lượt thoại cần xem / tổng lượt | 16/48 | 12/48 |
| A–E · Lượt thoại có cờ | 349 | 297 |
| A–E · Dòng cần duyệt trước thao tác | 3.232 | 3.128 |
| A–E · Dòng còn lại sau 8 lựa chọn nhóm | 1.597 | 1.493 |
| A–E · Vị trí chặn | 30 | 30 |

Trên A–E, 52/52 lượt bỏ cờ khớp chữ, tên và khoảng lời trên trang gốc. G1 vẫn mở. PDF3 yêu cầu ≤ 10% lượt thoại chuẩn cần xem trước thao tác trên từng phim dài độc lập, chấm riêng VI và EN.

<a id="pdf-layout-gate"></a>
### Hai lỗi chặn mở thử G1 · [P29–P31](../import-screenplay-pdf/p29-p31.md)

| Mốc | Lỗi đã tái hiện | Điều kiện kiểm lại trước khi qua |
|---|---|---|
| P29 · P0 · PDF2–3 | Trang 2 đổi từ dọc sang ngang ở cả VI và EN. Sau duyệt dòng 4, tên lặp ở dòng 5 thành lời thoại, lời thật ở dòng 6 thành hành động. Không có cờ ở hai dòng này, vẫn có thể xác nhận. | 4/4 mẫu đúng cả 9 dòng, giữ hai lượt `[3, 6]` và `[9]`. Kiểm 10 biến thể và 12 ca duyệt nhóm, kể cả khi thiếu cả hai dấu nối. Nếu chưa chắc, báo mọi dòng nghi vấn và chặn xác nhận. Kiểm lại bản mở từ SQLite. |
| P30 · P1 · PDF1–3 | Trang 2 của EN-2 xoay 90°. 5 dòng thành 25, hai cảnh còn một. Báo nhiều cột quá muộn. Trước sửa có 27 dòng cần xem và 6 dòng chặn. Tại máy, `65807a62` chặn đúng 12/12 mẫu lỗi, cho qua 15/15 mẫu an toàn ở từng cấu hình VI/EN × 320, 390, 1440 px. Mobile chạy lại đạt 62/62. Sau khi nhận #927, P30 tại `4067bf64` qua 24 mẫu PDF tại máy. [#928](https://github.com/thomasMinh1995/firstframe-ai/pull/928) đã vào [dev f67ebf25](https://github.com/thomasMinh1995/firstframe-ai/commit/f67ebf25283139fc1cee6516381ed00dab1c7164). | 9/9 ca chữ xoay báo đúng trang và chặn trước phân tích. 3/3 bản 0° và 3/3 bản bù góc có chữ thẳng vẫn đúng. Trang ngang có chữ thẳng phải tiếp tục đọc được. |

P31 đã tích hợp qua [#930](https://github.com/thomasMinh1995/firstframe-ai/pull/930). Đã so từng quy tắc tại máy trên cùng tệp trước thao tác. Còn kiểm lại P29–P31, an toàn P32, hồi quy P33–P34 và P35–P38 trong phiên đăng nhập staging. Báo riêng VI và EN, không đặt số lượt tối thiểu phải giảm cho từng ngôn ngữ. Chỉ giữ quy tắc giảm được lượt duyệt dư, giữ đủ cảnh báo bắt buộc và khớp đáp án ở 100% vị trí bỏ cờ. P31 không thay thế nghiệm thu G1.

### Hồi quy P22–P26 và nghiệm thu P27

| Mốc trên A–E | Trước thao tác | Sau 8 lựa chọn nhóm | Vị trí chặn lưu |
|---|---:|---:|---:|
| [P26 · 45c5ccb7](../import-screenplay-pdf/p19-p28.md#p26-results) | 3.244 | 1.609 | 10 |
| [P25 · 015042d1](../import-screenplay-pdf/p19-p28.md#p25-results) | 3.232 | 1.597 | 30 |

P25 bỏ 12 cảnh báo chỉ dẫn ở A. Mẫu D có thêm 20 dòng phải xác nhận thứ tự trong số các dòng đã cảnh báo. Cả hai bản bao phủ 1.635 dòng qua tám lựa chọn nhóm. Đối chiếu riêng từng phiên bản khi kiểm hồi quy. P27 chấm từng phim độc lập theo PDF1–PDF6.

| Mốc | Bằng chứng để kết luận |
|---|---|
| P22 · Hồi quy | Kiểm cả vị trí thừa và sót, các tiêu đề có mã, lời gọi và ba cảnh đầu mẫu C. Đối chiếu lại 296 mốc bỏ sót ban đầu. Chạy cùng tệp với bốn tổ hợp UI và sáng tác VI/EN, yêu cầu cùng chữ, thứ tự, mã, vai và người nói. Đổi UI phải giữ lựa chọn sáng tác. |
| P24 · Hồi quy | Tách 126 chân trang A và 86 nhãn bản sửa E khỏi nội dung, giữ đủ dòng nguồn. Giữ tên cuối trang 85 của E và đúng người nói qua trang ở EN-1. Kiểm lại VI-1, EN-1 và hai mẫu MIX. |
| P23 · Hồi quy | Kiểm VI-2, EN-2, MIX-1 và mẫu E trang 25, 80, 85–86. Kiểm tên cuối trang, lượt thoại qua trang, đổi vai rồi hoàn tác. Không loại dòng chỉ vì trùng chữ hoặc tự coi tên chưa rõ là đúng. |
| [P26 · Hồi quy](../import-screenplay-pdf/p19-p28.md#p26-results) | Kiểm bản tạm trên A–E và mẫu EN. Sau tám lựa chọn còn 1.609 dòng. Loại 138 ngoại lệ khỏi nhóm, giữ 10 vị trí chặn. Kiểm bỏ chọn, hoàn tác và vô hiệu xác nhận khi sửa. |
| [P25 · Hồi quy](../import-screenplay-pdf/p19-p28.md#p25-results) | Trên D, đối chiếu 4 dòng trang 8, 8 dòng trang 30 và 8 dòng trang 114. Sửa chữ hoặc vai phải xác nhận lại. Với MIX-2, kiểm riêng thứ tự hai cột dù điểm cảnh và thoại cao. Cảnh báo đúng trang, chặn lưu nếu không bảo toàn được thứ tự. Kiểm montage, chỉ dẫn, cảnh im lặng và cảnh rỗng. |
| P27 · Độc lập | Chấm từng phim theo PDF1–PDF6, có bản gốc, bản tự động và bản sau duyệt. Kiểm tải qua proxy, RAM đỉnh, điện thoại thật, máy 8 GiB, trang trộn ảnh và chữ, xoay, chữ ẩn, nhiều cột, giới hạn và khôi phục. |
| P27 · Staging khi được phép | Xác minh [dung lượng và phiên bản](../staging-capacity-recovery/plan.md#capacity-g0-g1) trước khi chạy. Theo [quy trình staging](https://github.com/thomasMinh1995/firstframe-ai/blob/e9fdc33cda1699c82ba8c4c2fa92e0647f2e9f7b/deploy/staging/README.md), thử phim dài tổng hợp VI, EN và một ca trộn. Chọn → xem trước → sửa → xác nhận → mở cảnh đầu, giữa, 61 và cuối nếu có → sửa câu cuối → tải lại → xuất v1 và bản sửa. Đối chiếu dấu, thứ tự, tên, lời và nguồn. Thử lệch cờ, tắt PDF, đọc và lưu v2, kiểm TXT/Fountain. |
| P32 · Trước tạo mới | Mẫu tổng hợp ba trang ở cả hai giao diện VI/EN có 12 dòng trong **Chỉ lưu nguồn**, 0 dòng dàn trang cần duyệt. Không tự xác nhận. Trả nhóm số trang về duyệt phải thấy 6 dòng, chưa chọn sẵn, hoàn tác về 0. Trả một mã cảnh phải thấy 1 dòng. Chọn chỉ giữ ở nguồn rồi sửa mã thành `99` phải thấy 3 dòng. Hoàn tác rồi sửa tiêu đề để kiểm cả hai mã được đưa về duyệt. Mọi sửa đổi hủy xác nhận cuối. Giữ mọi cảnh báo bắt buộc, chặn ghi sớm. |
| P32 · Toàn trình | Trên mẫu gốc, sau xác nhận chỉ tạo một dự án, giữ đủ 12 quyết định `keep_source_only` và vị trí nguồn. Lưu, mở lại, sửa và xuất v1/v2 đúng chữ, vai, người nói và thứ tự. Không đưa số trang hay mã lề vào lời thoại. Kiểm riêng trong môi trường cách ly, thiếu quyết định trả 422, bản duyệt sai trả 409, cả hai đều không tạo dự án. |
| P33 · Bảng mã | P33 · [#934](https://github.com/thomasMinh1995/firstframe-ai/pull/934) đã vào `bdcc1421`. [P33 · hai mẫu trên staging](https://github.com/thomasMinh1995/firstframe-ai/blob/a28ed08c4f4a4ab9110e8fcb08dfc9e52bd24241/docs/plans/import-screenplay-pdf/p32-p34.md#L109-L113) tại `430fb4b7` chỉ đến bản xem cuối. Kiểm Unicode giữ chữ và 0 cờ, VNI còn 3 cờ trước khi chọn và 0 sau chọn. Thử đổi cách đọc, hoàn tác và xác nhận lại. |
| P34 · Trước tạo mới | Dùng mẫu VI, EN và trộn. Kiểm chỉ dẫn nhiều dòng, tên ghép, nhãn OMITTED, cặp MORE/CONT’D, tên lặp và đầu trang. Trả dòng về duyệt, sửa tên hoặc lời để kiểm lại cả cặp dấu nối, hoàn tác và kiểm ca thiếu dấu hoặc đổi khổ. Giữ cảnh báo và chặn khi thiếu căn cứ. |
| P34 · Toàn trình | Sau xác nhận, mỗi mẫu P34 ba trang giữ 25 dòng nguồn, 9 quyết định chỉ lưu nguồn và 3 cảnh. Mẫu P32 riêng giữ 12 quyết định. Mở lại và xuất đúng cả hai bản, thử lại sau mất phản hồi chỉ tạo một dự án. |
| [P35–P37 · Trước tạo](../import-screenplay-pdf/checklist.md#g1-regression) | Sau xác nhận thứ tự vẫn phải duyệt vai. Kiểm tên có chú thích, lời nối, phần mở đầu và cụm trống. Đối chiếu A–E theo từng phim, ghi cả trước thao tác và sau lựa chọn. Hủy trước tạo dự án. |
| [P38 · Trước tạo](../import-screenplay-pdf/checklist.md#g1-p38) | D đúng 3/3 cụm, 21 dòng hiển thị, 20 chặn. Sau xác nhận thứ tự còn 77 dòng cần duyệt và bản cuối vẫn khóa. Hoàn tác khôi phục 20 chặn. Dừng nếu sai người hoặc thứ tự. |
| P35–P38 · Toàn trình | Dùng mẫu tổng hợp khi được phép. Chỉ tạo một lần, giữ nguồn tiêu đề, vai và thứ tự ở bản nhập. Mở lại và xuất cả v1 lẫn bản sửa. Nếu SHA đổi, kiểm lại cả hai lượt. |
| Quyết định G1 | G1 chỉ đạt kỹ thuật khi đủ PDF1–PDF6 và qua hai lượt trên cùng SHA staging có #932, #934, #939, #948, #950, #956 và #977. Trong phiên đăng nhập, kiểm lại P29–P31, an toàn P32, hồi quy P33–P34 và P35–P38 rồi dừng trước khi tạo dự án. Khi được phép, kiểm toàn trình từ chọn tệp đến xác nhận, lưu, mở lại và xuất v1/v2. Giữ cờ PDF mặc định tắt. Pilot 5 tác giả cần quyết định riêng. |
| P28 · [Quyết định](https://github.com/thomasMinh1995/firstframe-ai/blob/9feca6dc06e563d7e65327a0abdc911cc18b3c1a/docs/plans/import-screenplay-pdf/p27.md#L77) | Giữ quy tắc, giảm cảnh báo vắt trang khi có căn cứ và giữ đối chiếu thứ tự khi mơ hồ. Không yêu cầu PR, API, gọi model hoặc chờ P28 để kết luận G1. |

Đối chiếu A1–A9 nhập PDF trong báo cáo P17 và hồi quy [A1–A9 nhập văn bản](../import-screenplay/acceptance.md) riêng theo SHA. G2 trên TXT/Fountain chỉ cần G0 và xác nhận bộ nhập văn bản. G2 trên PDF còn cần G1 đạt PDF1–PDF6 và cả hai lượt trên cùng SHA staging có P38 (#977), gồm kiểm lại P29–P31, an toàn P32, hồi quy P33–P34 và P35–P38, sau đó kiểm toàn trình. Khi G1 đạt, kiểm hồi quy G2 trên bản dài.

### PDF1–PDF6 áp dụng tại P27

Giữ tiêu chí nền P27. Nghiệm thu G1 hiện hành còn yêu cầu cả hai lượt trên cùng SHA staging có P38 (#977) theo mục Quyết định G1 ở trên.

Kế thừa [checklist #894](https://github.com/thomasMinh1995/firstframe-ai/blob/e9fdc33cda1699c82ba8c4c2fa92e0647f2e9f7b/docs/plans/import-screenplay-pdf/checklist.md) và [tiêu chí P27](https://github.com/thomasMinh1995/firstframe-ai/blob/e9fdc33cda1699c82ba8c4c2fa92e0647f2e9f7b/docs/plans/import-screenplay-pdf/p19-p28.md#L124-L145). Chốt các ngưỡng còn lại trước khi mở tập độc lập. So đọc phẳng, tự động có bố cục và sau duyệt trên cùng nguồn. Báo tử số, mẫu số, ca không áp dụng theo từng phim, ngôn ngữ, font và loại lỗi. Không dùng điểm sau sửa thay điểm tự động hoặc lấy trung bình giữa các ngôn ngữ để bù ca trượt.

| Mã | Thao tác và ngưỡng nghiệm thu |
|---|---|
| PDF1 · Chữ và trang | Kiểm kê 100% trang kể cả bìa, trắng và chú thích. Bảng chuyển tổng hợp đúng 100%. CER ≤ 0,5% từng phim theo quy tắc chuẩn hóa, tách VNI và Unicode. Không mất hoặc lặp dòng sau duyệt. |
| PDF2 · Cảnh | Ghép 1–1 theo vị trí. Đã chốt F1 ≥ 98% trên từng phim. Báo riêng precision và recall, không đặt ngưỡng chặn riêng cho hai chỉ số này. Không sinh cảnh giả từ lời gọi. |
| PDF2 · Thoại | F1 ranh giới lượt ≥ 95%. Đúng cả khoảng nguồn và người nói ≥ 95% tổng lượt chuẩn, lượt thiếu tính sai. Không gán sai mà thiếu cảnh báo. Kiểm vắt trang, chỉ dẫn và cảnh im lặng. |
| PDF3 · Duyệt | Trước thao tác, lấy số lượt thoại chuẩn cần xem, kể cả cờ bắt buộc, chia tổng lượt chuẩn của chính phim đó. Mỗi lượt tính một lần. Nếu phim không có lượt chuẩn, ghi N/A và kiểm thoại giả riêng. Yêu cầu ≤ 10% trên từng phim dài độc lập, tối thiểu một phim VI và một EN. Không gộp phim. Thiếu tập độc lập hoặc nhãn đã phân xử thì chưa đủ bằng chứng. Ghi riêng thời gian, số quyết định và lỗi ngoài cảnh báo. Sau duyệt không sai người, thiếu, lặp hay đảo thứ tự ngoài lựa chọn. Không ẩn lỗi hoặc bỏ qua xác nhận bắt buộc. |
| PDF4 · Lưu | 0 nội dung rời máy trước xác nhận, 0 gọi AI khi nhập. Nhấp đôi, mất mạng và gửi lại cùng mã cho đúng một dự án. Bản gốc, v1, lịch sử và PDF v1/v2 giữ đúng khối, tên, dấu và câu cuối trên VI, EN và ca trộn. Không tự dịch. |
| PDF5 · Hiệu năng | Khóa máy chuẩn 8 GiB, CPU và trình duyệt. Trên 20 lần với mẫu tương đương 115 trang, p95 tới lúc duyệt ≤ 15 giây, nhảy cảnh ≤ 250 ms, hủy ≤ 1 giây. Ghi đỉnh RAM, kích thước yêu cầu, dung lượng DB sau 20 lần sửa, số lần ghi. Báo riêng máy thật, mobile và sát trần. |
| PDF6 · Khôi phục | Qua proxy thử 413, ghi lỗi giữa giao dịch, cờ UI/API lệch, phiên cũ, khôi phục DB cách ly và A1–A9 TXT/Fountain. Tắt nhận mới vẫn tra cứu, đọc nguồn, sửa, mở lại và xuất phim dài. Chỉ quay về bản đọc và ghi được v2. |

**Mục tiêu theo dõi riêng** — P26 đặt mục tiêu giảm ≥ 80% dòng cần xem trên từng mẫu A–E so với nền P19 trước sửa tay. Trước thao tác, tổng giảm 20,4% ở P26 và 20,7% ở P25. Ở P25 chưa mẫu nào đạt 80%. P33 tại máy đạt 3/5 phim. P34 tại máy còn 511 dòng, giảm 87,5% so với P19. Đạt 5/5 phim. Đây là kết quả hồi quy. So theo khoảng nguồn gốc nếu đổi cách tách dòng. Gom nhiều dòng vào một nút không làm giảm số dòng. P27 theo dõi thêm CER ≤ 0,1%, precision và recall cảnh ≥ 99%, đúng cả lượt và người nói ≥ 98%. Các mục tiêu này không chặn phát hành.

<a id="pdf-ai"></a>
### PDF-AI · G4–G5 trên dự án PDF v2

[Điều kiện mở riêng](plan.md#pdf-v2-ai) áp dụng sau khi G1 đạt PDF1–PDF6 và cả hai lượt trên cùng SHA staging có P38 (#977), gồm kiểm lại P29–P31, an toàn P32, hồi quy P33–P34 và P35–P38, sau đó kiểm toàn trình. P28 được xét riêng. Các ca sau không phải yêu cầu bật AI để nghiệm thu nhập PDF. Chạy với provider giả trước. Nếu được duyệt đo thật, dùng tập được phép và hạn mức riêng trước khi quyết định mở cho người dùng.

| Ca | Kết quả bắt buộc |
|---|---|
| PDF-AI1 · Mặc định tắt | Bật nhập PDF, tắt AI cho v2. UI không mời gọi, API có quyền trả 422 `feature_ai_unavailable` trên đường AI bị chặn. Gọi trực tiếp, tiếp tục và thử lại đều không gửi tới provider. Nhập, sửa tay và xuất vẫn được. |
| PDF-AI2 · Quyền và giới hạn | Thử sai chủ, giả nguồn v2, đổi phiên bản, thu hồi đồng ý, vượt hạn mức và tác vụ chưa duyệt. Không gửi dữ liệu, không ghi kết quả. Kiểm riêng dự án TXT/Fountain vẫn hoạt động như trước. |
| PDF-AI3 · Đọc trước ghi | Thử cảnh 61, 100, 101 và sát trần. Chỉ gửi đoạn được phép, loại trừ tệp PDF và các dòng chỉ lưu nguồn. Kiểm G4a theo tác vụ. Chỉ yêu cầu K3 khi mở G4b trên PDF v2. Quyền đọc không mở áp dụng đề xuất. |
| PDF-AI4 · Áp dụng và dừng | Khi thử G5 có phép, kiểm R1–R3, K4a–K4h. Tắt cờ giữa lượt, bỏ phản hồi muộn, chặn duyệt cũ, giữ nháp, lịch sử và PDF. Đối soát lượt đã gửi. |

Khóa SHA, cấu hình, tập phim và đáp án trước khi mở tập độc lập. Chỉ xác nhận phạm vi đã đo. Mẫu VNI mô phỏng không đủ xác nhận mọi font thật.

### Hồi quy nền P01–P18 trong các lượt P19–P27

Theo [hồ sơ #894 tại P18](https://github.com/thomasMinh1995/firstframe-ai/blob/9b0d8481658ec5514a9a9b8ecdf43ac6df2e2435/docs/plans/import-screenplay-pdf/plan.md), mẫu SQLite P09 giữ v1 sau 20 lần tự lưu trên 101 cảnh, phản hồi 763.754 byte. Dùng làm mốc so sánh. Chạy lại qua proxy với dữ liệu v2 từ P10–P12, chọn PDF qua P13, duyệt và mở lại qua P14–P16. Ghi riêng giới hạn máy chủ, trình duyệt và proxy.

Các số dưới đây lấy từ [biên bản P06–07](https://github.com/thomasMinh1995/firstframe-ai/blob/810c485589e834b2208282cc54dc2ec97f012c84/docs/plans/import-screenplay-pdf/plan.md). Đây là dữ liệu tổng hợp phục vụ thiết kế ca thử. Kích thước hợp đồng thật có thể khác.

| Mốc | Ca thử cần giữ | Kết quả bắt buộc |
|---|---|---|
| P08 · Đọc | Dự án PDF v2 hợp lệ và bản thiếu hoặc sai tham chiếu nguồn. Thử cả dự án v1 quá 60 cảnh. | Chỉ nhận giới hạn dài với nguồn v2 do server xác lập. Mở đúng cảnh 61, 100, 101. Giao diện không đưa dữ liệu dự án PDF sang công cụ AI. Xác minh riêng ở API trước khi bật nhập. |
| P09 · Ghi | Dựng sẵn dự án dài trong DB thử. Sửa cảnh cuối, tự lưu, tải lại, sửa tiếp, thử xung đột hai tab rồi chọn xuất từng phiên bản. | Đúng nội dung, thứ tự, người nói, phiên bản và ID cảnh. Ghi lỗi giữ nháp. Kiểm 20 lần tự lưu, số bản thực được giữ, độ trễ, RAM và dung lượng trả về. Nếu lịch sử vượt ngân sách đã khóa, thử tải theo yêu cầu và kiểm lại việc so hai bản ở G2. |
| P10–12 · Dung lượng | Mô phỏng P06 cùng trần cấu trúc cho 7.797.816 và 9.855.866 byte. Đo lại UTF-8 sau tuần tự hóa cho cả nhập và sửa. Thử dưới, bằng và trên trần hiệu lực qua proxy. | Áp dụng đồng thời giới hạn cấu trúc, 200.000 ký tự mỗi cảnh và giới hạn byte nhỏ nhất giữa API và proxy, tối đa 8 MiB theo cấu hình mặc định. Tách lỗi ký tự không hợp lệ khỏi lỗi dung lượng bằng ca quá cỡ chỉ chứa chữ hợp lệ. Báo trước gửi, giữ bản duyệt. Khi gửi trực tiếp quá cỡ, trả 413 và không ghi dở. |
| P11 · Đối chiếu chữ | Giữ hồi quy [lỗi khoảng trắng đã sửa](https://github.com/thomasMinh1995/firstframe-ai/pull/905). Thử dòng toàn chữ a, số 0, tên và thoại cùng dòng, tab, khoảng trắng không ngắt, BOM và dấu Việt. | So JavaScript và Python khi xác định dòng trống, tách tên và lời. Không bỏ chữ hoặc số có nghĩa. Giữ nguyên nguồn. Kiểm riêng v1 và v2 rồi chạy lại A1–A9. |
| P14 · Duyệt | Đổi vai, người nói, sửa dòng, hoàn tác, đổi bảng mã và thử Escape khi còn sửa dở trên 320 px. | Từ chối bỏ thì giữ bản sửa. Hoàn tác hết không chặn đóng. Đổi nguồn vô hiệu xác nhận cũ. Kiểm lại khi tích hợp tour nền. |
| P15 · Điều hướng | Dùng lại mẫu 115 trang, 4.255 dòng, VI/EN, 320/390/1440 px. Thử nhảy trang 61, cảnh cuối, quay về dòng, bàn phím và IME. | Giữ đúng dòng, tiêu điểm và sửa dở. Đo lại p95 mở, nhảy cảnh và đóng sau khi đọc. Tách kết quả trên máy thử khỏi thử thiết bị thật. |
| P16–P18 · Xác nhận và phục hồi | Lặp nhấp đôi, mất phản hồi trước và sau ghi, đổi tài khoản, tắt PDF và lỗi cấu hình. | Mỗi mã xác nhận tạo tối đa một dự án. Sau ghi chỉ tra cứu. Giữ v1, người nói qua dòng chỉ dẫn, sửa dở và quyền truy cập. |

## 3. Ma trận T1–T12

Mỗi ca phải có một biến thể giữ nguyên ý đồ và một biến thể gây lỗi. Thử đọc, chỉnh, hủy, lưu và mở lại khi áp dụng. Lỗi dữ liệu phải được chặn trước ghi. Gợi ý nghệ thuật không chặn biên kịch tự quyết định.

| Mã | Tình huống và thao tác | Đạt khi |
|---|---|---|
| T1 · Chi tiết ở xa | Liên kết vật được trao ở cảnh 3 với vật có tên gọi khác ở cảnh 80. Sửa cảnh 3, đổi tên, thử xóa khối rồi khôi phục v1. | Chỉ đúng mốc liên quan, giữ đúng nguồn v1. Khối bị xóa chuyển sang cần xem lại. Không ghép nhầm cảnh trùng tiêu đề. |
| T2 · Danh tính và giọng | Hai người đổi vai trong một khoảng cảnh, có người nghe thứ ba. Sau đó trở lại vai ban đầu. | Đúng tên in, ý thức, người nghe và xưng hô trước/trong/sau. Không báo lỗi ngoại lệ đã duyệt. Đổi nhầm người nói phải bị phát hiện. |
| T3 · Biết và tin | Khán giả biết người gửi tin, người nhận tin nhầm danh tính. Dời cảnh bật mí sang sau cảnh đối thoại. | Cảnh trước không dùng thông tin tương lai. Hệ thống chỉ ra câu làm lộ bí mật, giữ được lời đánh lạc hướng hợp lệ. Đổi thứ tự kể không đổi thứ tự sự kiện. |
| T4 · Luật và lời kể | Người kể đưa thông tin sai, một luật có ngoại lệ đã duyệt. Thử thêm một hành động thật vi phạm luật. | Phân biệt lời kể với sự kiện. Chỉ cảnh báo hành động vi phạm, dẫn cả luật và cảnh xảy ra. Không có nguồn thì báo chưa rõ. |
| T5 · Nhóm và thời gian | Nhóm bạn thời trẻ có số người khác hiện tại, một người vắng mặt có chủ ý. Nối hai cảnh bằng ánh sáng. | Giữ danh tính qua tuổi, không tự thêm người. Theo dõi lời hứa, lần nhắc, thu hồi và kết mở. Cảnh hồi tưởng không bị coi là lỗi nối thời gian. |
| T6 · Ngân sách | Đặt liên kết bắt buộc ở đầu, giữa, cuối phim. Thử dưới, bằng, vượt trần với Unicode và schema thật. | 100% mục bắt buộc có nguồn đúng, 0 thông tin cấm lọt vào phần Writer. Nếu riêng phần bắt buộc vượt trần thì 0 lần gọi, trả lý do và cho sửa tay. Không tự bỏ cảnh đích. |
| T7 · Phiên bản | Gửi viết cảnh, đổi cảnh, sửa nguồn ở tab khác, lỗi mạng, tiếp tục với model hoặc bộ nhớ đã đổi. | Kết quả cũ không ghi lên bản mới. Giữ bản đang viết, chặn trộn checkpoint, 0 gọi trùng. Đổi đề xuất sau xem trước phải xem lại. |
| T8 · Hàm ý | Với Vải đầu mùa, thử giảm lời giải thích, giữ im lặng, đổi một câu và thử thay bằng cử chỉ. | Có thể từ chối toàn bộ. Chọn sửa thoại không đổi loại khối hay động tác kéo ghế. Đổi thành hành động chỉ theo phạm vi đã chọn. Kiểm diễn đọc và lời cuối. |
| T9 · Coverage | Gieo một lỗi giữa hai nhóm cảnh và một mâu thuẫn giả do hồi tưởng. Ngắt đọc giữa chừng. | Phân biệt hai trường hợp, dẫn được hai đầu mâu thuẫn thật. Mọi nhận xét mở đúng nguồn. Chỉ ghi toàn phim khi đã đọc đủ 100% cảnh đúng phiên bản. Không bịa nhận xét khi không có lỗi. |
| T10 · Cảm xúc | Một nhân vật tỏ ra vui khi đang buồn, một người khác không thay đổi. Xem theo nhóm rồi theo cá nhân. | Phân biệt biểu hiện và cảm xúc được xác nhận. Không bịa động cơ, không ép mọi người thay đổi. Mốc thiếu căn cứ để trống. |
| T11 · Dàn dựng | Thử nối hai cảnh bằng âm thanh, ánh sáng hoặc chuyển động. Khóa số diễn viên và địa điểm. | Phương án có thể diễn và quay theo giới hạn, chỉ ra hai cảnh liên quan. Hủy không đổi văn bản. Chọn một phương án không áp dụng những phương án còn lại. |
| T12 · Định tuyến | Đổi model của một bước, chạy thủ công, tự động, nối nháp, cấu hình sai, lỗi 429/503 và quay về mặc định. | Model yêu cầu và thực dùng khớp từng bước, 100% lượt gửi đối soát được. Không tự chuyển dịch vụ. Sai cấu hình dừng trước gọi. Cấu hình một model hoạt động lại trên dự án mới. |

**Tiêu chí kỹ thuật** — Tất cả ca áp dụng và phản ví dụ cố định phải đúng. Kiểm thử giả chỉ xác minh hành vi phần mềm. Với kết quả sinh, lưu cả ca trượt, bị chặn và chưa chạy. Một vi phạm bắt buộc loại ứng viên khỏi đề nghị bật cho phạm vi đó.

<a id="r1-r4"></a>
### R1–R4 · Tình huống từ demo cần kiểm lại

Các ca dưới đây mô tả rủi ro ở demo, gồm cả phản hồi AI giả lập. Chưa có kết luận về lỗi tương ứng trên sản phẩm. Viết ca tái hiện trước khi mở phần phụ thuộc, kiểm ở cả UI và máy chủ nơi có ghi.

| Mã và mốc | Thao tác | Điều kiện đạt |
|---|---|---|
| R1 · G2/G3/G5/G7 | Tab A lưu câu mới v7. Tab B còn v6 đánh dấu việc ở G2 P1, sửa quyết định G3, xác nhận cảnh báo, duyệt, hoàn tác hoặc sửa hồ sơ. Thử từng lệnh riêng. | Lệnh độc lập chỉ cập nhật đúng mục, không gửi lại kịch bản. Ghi phụ thuộc nguồn cũ trả xung đột và giữ nháp. Tải lại vẫn đúng v7. Lặp với dự án khác và tài khoản khác. |
| R2 · G4a/G4b/G5 | Từ C1 đặt “Huy chỉ được đi bộ” cho toàn phim. So yêu cầu Writer, Critic, Impact khi thử G4b, Góp ý AI, sửa câu và thử lại ở C3. Đổi phạm vi về C1. | Cùng mã quyết định và phiên bản ở mọi đường liên quan khi áp dụng toàn phim. Không áp nhầm ở C3 khi chỉ dành C1. Thiếu căn cứ bắt buộc thì dừng trước gọi. |
| R3 · G3/G5 | Giữ nguyên câu, đổi MẸ thành HUY. Lần lượt khóa chữ, người nói, hành động và ý nghĩa. Thử sửa trực tiếp, nhận gợi ý và khôi phục. | Khóa chữ bảo vệ chữ. Khóa người nói chặn đổi người dù chữ y nguyên. Khóa hành động chặn đổi hành động. Xung đột ý nghĩa cần tác giả quyết định. Không tự gỡ khóa. |
| R4 · G7 | Hai nhận định cùng loại, cùng trích nguồn. Xóa một, chạy tổng hợp lại, thử phản hồi đến muộn rồi hoàn tác. | Chỉ đúng ID bị loại. Mục còn lại vẫn dùng được. Mục đã xóa không tự trở lại. Hoàn tác kiểm phiên bản và khôi phục đúng một mục còn đủ quyền. |

<a id="memory-tests"></a>

### M5–M9 · [Vòng đời Story Memory](../story-memory-continuity/plan.md#memory-lifecycle) tại G3

G2 giữ M1–M4 chỉ đọc. G3 chạy liên tiếp cùng một quyết định rồi lặp lại với hai tab và hai dự án. Kiểm mỗi lần sau tải lại.

| Ca | Kết quả bắt buộc |
|---|---|
| M5 · Dùng | Chỉ tác động lần hiện tại, không tự tạo quyết định hay mẫu học. Hủy không đổi bản thảo. |
| M6 · Ghi nhớ | Sau xác nhận, lưu đúng nguồn, chủ, phạm vi và phiên bản. Thử sửa, bản cũ vẫn tra được. Gửi lặp không nhân đôi. |
| M7 · Khóa | Chọn hai loại khóa trên cùng nguồn. Kiểm R3 qua sửa tay, duyệt, khôi phục và hoàn tác. Từ chối thao tác sai quyền hoặc sai phiên bản. |
| M8 · Mở khóa | Bỏ đúng một khóa, giữ khóa còn lại. Bỏ khóa cuối vẫn giữ quyết định đã ghi nhớ. Không tự sửa câu. |
| M9 · Thu hồi | Còn khóa thì chặn. Khi đã thu hồi, loại khỏi ngữ cảnh mới, vô hiệu kết quả cũ. Khôi phục kịch bản không tự kích hoạt lại. |

### K1–K4 · [Checklist, ngữ cảnh](../story-memory-continuity/plan.md) và sửa từng câu

| Mã | Thử và kiểm |
|---|---|
| K1 · G2 | Tách tiến độ hệ thống, việc tác giả và cảnh cần xem. Tắt AI và Mực. Kiểm phần đọc trước, sau đó kiểm ghi việc cá nhân bằng K1a–K1b khi G3 chưa bật. |
| K2 · G2 | Tắt cả AI và Mực. Chọn dòng rồi quay lại. Giữ bản, điểm viết và nháp. Thử đổi thứ tự, xóa cảnh, trùng tiêu đề, đích cũ và đổi dự án. Chỉ mở đích còn hợp lệ. |
| K3 · G4b | Đổi câu hoặc chỉ đổi ý đồ. So tìm trực tiếp với phân tích ngữ nghĩa trên cảnh có liên hệ xa, diễn đạt khác, trùng chữ vô can và ngoại lệ có chủ ý. Tách cảnh đã sửa, nêu bằng chứng cho từng cảnh liên quan. Không dùng kết quả cũ sau khi đổi nguồn. |
| K4 · G5 | Xem nguyên văn và gợi ý ở hai cảnh. Sửa gợi ý thứ nhất, duyệt, bỏ qua câu thứ hai rồi hoàn tác. Chỉ câu đã duyệt đổi, truy được phần AI và phần người sửa. Xung đột giữ nháp, không ghi lặp. |

<a id="personal-tests"></a>

**K1a–K1b · [Việc cá nhân](../story-memory-continuity/plan.md#personal-checklist)** — Kiểm trong dự án không có Character Bible, tắt AI và Mực.

| Ca | Điều kiện đạt |
|---|---|
| K1a | Tạo việc chung và việc gắn cảnh, đánh dấu xong một việc, tải lại, mở lại việc đó rồi đổi thứ tự cảnh. Giữ đúng ID, trạng thái và số việc. Tự lưu, bỏ qua cảnh báo và hoàn thành tour không tự đóng việc. |
| K1b | Xóa đích, thử mất mạng, gửi lặp, hai tab cùng sửa, đổi tài khoản và dự án. Giữ việc mất liên kết, không tự gắn lại. Không tạo trùng, không lộ dữ liệu hoặc báo lưu thành công giả. Xung đột giữ nháp, không đổi kịch bản. |

<a id="k4-cases"></a>

**K4 · [Duyệt từng câu](plan.md#sentence-approval) và [tiếp tục nhiều cảnh](plan.md#multi-scene-review)** — K4a–K4d kiểm trong khối. K4e–K4h kiểm duyệt liên tiếp, ngoại lệ và mở lại. Chạy phần ngoại lệ K4g ngay khi có **Có chủ ý** ở G4b hoặc G5. Kiểm thêm hai tab khi G5 có duyệt câu, rồi kiểm H1 khi G7 có học.

| Ca | Điều kiện đạt |
|---|---|
| K4a | Trong một khối có hai câu giống nhau, dấu tổ hợp, emoji và xuống dòng, chỉ sửa lần thứ hai. UI và máy chủ xác định cùng khoảng, giữ nguyên từng ký tự ngoài khoảng. |
| K4b | Đổi người nói, ID, loại khối, chữ liền kề hoặc vượt ranh giới khối trong yêu cầu. Máy chủ từ chối ghi ngoài phạm vi, giữ bản gốc và nháp. |
| K4c | Duyệt một trong hai đề xuất ở cùng khối, rồi duyệt đề xuất cũ hoặc đổi khóa ở tab khác. Chặn bản cũ, yêu cầu xem lại. Gửi lặp cùng mã và nội dung chỉ ghi một lần, cùng mã khác nội dung bị từ chối. |
| K4d | Hoàn tác khi bản còn khớp chỉ đảo câu đã nhận và ngừng dùng mẫu liên quan. Thử lại sau khi sửa câu kế bên hoặc đổi nguồn. Nếu phiên bản lệch phải dừng, không phục hồi đè cả cảnh. |
| K4e | Có đề xuất A, B, C ở ba cảnh. Duyệt A làm thay đổi căn cứ của B, không ảnh hưởng C. B chuyển **Cần xem lại** và giữ nháp. C được xem lại trên phiên bản mới rồi duyệt riêng. Bản gửi cũ không được ghi. Thử thêm đổi khóa ở tab khác. |
| K4f | Ngắt mạng sau khi máy chủ ghi A. Tra cứu lại, tải lại dự án và tiếp tục. Chỉ có một lần duyệt A. Giữ nháp B, không nhảy qua mục chưa xử lý. Hoàn tác A khi hợp lệ phải kiểm lại B và không làm mất nháp. |
| K4g | Đánh dấu [Có chủ ý](../story-memory-continuity/plan.md#intentional-finding) một trong hai cảnh báo cùng cảnh. Quét lại với cách diễn đạt khác, sửa cảnh không liên quan và mở lại. Chỉ ẩn đúng mục đã xác nhận. Thử **Mở lại**, thay nguồn, ý đồ và khóa, mất quyền, lỗi lưu và kết quả đến muộn. Không che cảnh báo khác hay lỗi bắt buộc. Kiểm thêm [xung đột hai tab](#k4g-tabs) ở G5. |
| K4h | Tạo 10 cảnh, mỗi cảnh một mục. Duyệt nguyên 3, sửa và duyệt 2, xác nhận **Có chủ ý** 2, để sau 3. Mở lại với nguồn còn khớp phải thấy đúng 3 cảnh còn mở và 7 đã xử lý. Nếu hai câu sửa chỉ là nháp, phải còn 5. Thêm mục mở thứ hai vào cùng cảnh không tăng số cảnh. Mực chỉ dẫn đúng mục còn mở khi được yêu cầu. |

<a id="k4g-tabs"></a>

**K4g · Hai tab ở G5**

1. A và B cùng mở một đề xuất. B sửa và lưu nháp. A chọn **Có chủ ý** và nhận xác nhận từ máy chủ.
2. Giữ nguyên phiên bản kịch bản. B gửi lệnh duyệt từ bản cũ rồi gửi lại cùng mã thao tác. Máy chủ phải từ chối cả hai lần vì phản hồi đã đổi.
3. Tải lại hai tab. Ngoại lệ của A còn hiệu lực, nháp B còn nguyên, kịch bản và lịch sử duyệt không đổi. Không có mẫu học ở G7. Chọn **Mở lại** để kiểm tra nháp, không tự áp dụng câu.

**Đo K3** — Khóa trước nhãn cho từng cặp thay đổi–cảnh với người chấm độc lập, phân xử bất đồng. Tính trên cùng tập cảnh đủ điều kiện, loại cảnh vừa sửa. Báo số đúng, báo sai, bỏ sót và ca không trả kết quả. Đề xuất độ chính xác TP/(TP+FP) ≥ 85%, độ bao phủ TP/(TP+FN) ≥ 80%, tìm thêm liên hệ đúng so với G2. Mẫu số 0 ghi chưa đánh giá, không tính đạt. Đích hợp lệ phải mở đúng 100%, đích lỗi phải dừng. Không chấp nhận ghi ngoài duyệt, phá khóa hoặc lẫn dự án. Tách giả lập và chạy thật theo model, báo p50/p95, token và chi phí. Giữ riêng tiêu chí Critic bên dưới. Chấm phát hiện trước khi lọc **Có chủ ý**. Ghi riêng số cảnh báo ẩn đúng, ẩn nhầm và nhắc trùng. Không loại một ca sai khỏi mẫu số vì tác giả đã xử lý.

<a id="g4-decisions"></a>

### Quyết định riêng cho G4a và G4b

Lập hai phiếu theo mục 6, tách theo tác vụ, loại dự án, SHA, model và phiên bản ngữ cảnh. G4a kiểm việc chọn đúng nguồn. G4b đo khả năng phát hiện cảnh liên quan. Mỗi phần có quyết định bật, tắt và kiểm lại riêng.

| Phạm vi | Điều kiện | Khi chưa đạt |
|---|---|---|
| G4a · Context Manager | G3, T6–T7, R2 trên từng đường gọi, đối chứng A/D theo tác vụ. Chấm Writer và Critic theo mục 4.3, [nguồn cho Impact và sửa câu theo mục 4.4](#g4a-source-tests). Chạy với G4b tắt. | Giữ cấu hình đã kiểm còn an toàn. Dừng tác vụ thiếu nguồn hoặc vi phạm khóa và chặn các phần phụ thuộc. K3 không thay thế các kiểm tra này. |
| G4b · Ảnh hưởng ngữ nghĩa | G4a đạt trên đường phân tích. Kiểm R2 cho Impact, đo K3 so với G2 trên tập đã khóa, đúng nguồn và trong hạn mức. | Nếu K3 trượt, chưa chạy hoặc thiếu mẫu thì giữ G4b tắt, dừng quét sau lưu và bỏ kết quả ngữ nghĩa đang chờ. Giữ G2 cùng các tác vụ G4a đã đạt. |

**Thử tách hai phần** — Khi G4a đạt và G4b tắt, thử tìm trực tiếp ở G2, chọn cảnh thủ công, duyệt và hoàn tác nếu G5 đã đạt, rồi điều hướng bằng Mực nếu G8b khả dụng. Không gửi yêu cầu Impact, không hiện kết quả ngữ nghĩa cũ. Thử tiếp trường hợp K3 từng đạt nhưng nguồn G4a mất quyền. Phải dừng cả đường gọi phụ thuộc, giữ viết tay. Thử trên TXT/Fountain và riêng PDF v2 khi được phép.

<a id="profile-tests"></a>
### H1–H5 · [Hồ sơ sáng tác](../creative-profile-personalization/plan.md)

| Mã | Thử và kiểm |
|---|---|
| H1 | So tắt học, chỉ xem, bỏ qua, nhận nguyên câu, lưu nháp, đánh dấu việc, **Có chủ ý**, sửa chưa duyệt, lệnh duyệt bị từ chối ở K4g và sửa rồi duyệt có đồng ý. Chỉ ca cuối đủ điều kiện tạo mẫu. |
| H2 | Mở nguồn, phân biệt suy luận và xác nhận, sửa một nhận định. Không tự ghi quyết định vào Story Memory hoặc vượt khóa. |
| H3 | Đổi người, dự án, phiên bản và phạm vi nhân vật. Chỉ gợi ý hợp lệ mới nhận mục cho phép. Thử hai tab và nội dung có chỉ dẫn giả. |
| H4 | Kiểm tắt học, tắt dùng, xóa, quên và hoàn tác khi đang tổng hợp. Theo [thời hạn G7](../creative-profile-personalization/plan.md#retention), giả lập ngay trước, đúng và sau hạn hoàn tác, hạn mẫu, hạn nhận định, dọn dữ liệu và bản sao. Phục hồi bản cũ có và thiếu nhật ký thu hồi. Không rò nội dung qua cache, log hoặc tái dùng mục đã loại. Kiểm R4. |
| H5 | So bật/tắt trên cặp cùng tác vụ, khác đoạn học. Chấm mù độ hợp giọng, mức sửa thêm, lỗi ý đồ, thời gian và chi phí. Ghi cả ca từ chối. |

<a id="tour-tests"></a>
### U1–U6 · [Mực](../muc-adaptive-guidance/plan.md)

**Hồi quy T3** · #980 đã đóng. Ghi cả lần đầu trượt và lần thử lại của #1015. Xác minh [ba hành trình](../muc-adaptive-guidance/plan.md#g8-entry-993) trên cùng SHA và [T3](../muc-adaptive-guidance/plan.md#g8-t3-scroll) ở 390 px. Khi bỏ qua phải giữ cảnh, nháp, tiêu điểm, vùng chọn và độ lệch cuộn tuyệt đối dưới 3 px. Cần G2 phần đọc đạt.

**Trước G8a** · G2 phần đọc phải đạt. Ghi [phiếu #993](../muc-adaptive-guidance/plan.md#g8-entry-993) riêng theo từng đường vào. [Kiểm chuyển tiếp](../muc-adaptive-guidance/plan.md#g8-handoff) trên cùng SHA cho đường trực tiếp, mở từ Hướng dẫn rồi trở về và thoát tour khi đang viết. Ghi riêng kết quả từng đường. Mẫu không được làm thay đổi tiến độ Workspace. Giữ U1–U6 để nghiệm thu Mực sau này.

| Mã | Thử và kiểm |
|---|---|
| U1 | Kéo, đặt lại, dùng bàn phím, giảm chuyển động, thu màn hình, chuyển chế độ. Đích nhìn thấy, không che câu đang viết. Tắt vẫn hoàn tất tác vụ. |
| U2 | Kiểm từng dòng trong [bảng 7 bước](../muc-adaptive-guidance/plan.md#tour-events) có mô tả, một ca đúng và các ca phải chờ. Đúng thì chuyển một lần. Thử sự kiện trùng, sai phiên, đổi dự án, tự lưu sớm và lỗi lưu. [Mẫu 6 màn](../tour-vai-dau-mua/plan.md#sample-steps) không tăng tiến độ thật. |
| U3 | Sai hoặc dừng lâu, chờ nhắc rồi xem làm mẫu. Không ghi, không gọi AI. Trả lại bước cũ để tự làm. Kiểm dừng nhắc khi gõ, ẩn tab và đóng. |
| U4 | Làm đúng độc lập nhiều lần rồi mở lại, đổi người, đặt lại hoặc xem toàn bộ. Bước thành thạo được bỏ qua đúng phạm vi. Xem mẫu không tính thành thạo. |
| U5 | Đi từ cảnh báo đến nguồn và quay về. Với [Critic ba nguồn](../muc-adaptive-guidance/plan.md#u5-critic), **U5a** giữ nguyên nguồn, để nháp ở trình viết rồi mở thẻ 3 (đích sửa) → 1 → 2 (đối chiếu). Chỉ làm nổi bật thẻ đã chọn, giữ nguyên đích sửa. Quay lại đúng vị trí viết, giữ nháp và vùng chọn. **U5b** sửa đầu vào chưa lưu, chặn cả ba đích và lệnh sửa từ góp ý cũ. Chỉ mở khi FirstFrame xác minh lại đủ nguồn và tác giả chọn lại. Cả hai ca thử thu hồi từng thẻ khi đang xem hoặc chờ mở. Hủy chỉ dẫn cũ, không nhảy sang thẻ khác. Điều hướng trên bản sạch có 0 lượt ghi. Với cùng lịch sửa, số lần, thời điểm và nội dung tự lưu phải khớp khi bật và tắt Mực. Thử cả lúc đang lưu và lưu lỗi. Thử mất mạng, tắt AI, xóa đích, đổi phiên bản, gợi ý đến muộn. Lặp K4h khi bật và tắt Mực. Hủy lời nhắc tới mục vừa đóng, tôn trọng **Để sau** và chỉ nhắc lại khi đủ điều kiện. Không nhảy nhầm, giữ nháp và tiêu điểm. |
| U6 | Ngoài tour, so bật/tắt nhắc chủ động, bỏ qua và tạm ẩn. Đo số nhắc sai, gián đoạn, tỷ lệ tự hoàn tất. Không lưu phím gõ hay nội dung. |

Với pilot ở mục 5, đảo thứ tự có/không Mực trên hai nhiệm vụ tương đương. Tách lần người viết tự làm được và lần cần mẫu. Ghi riêng số người tắt trợ giúp. Đánh giá H5 ở lượt khác để tránh lẫn hiệu ứng.

## 4. Cách tách tác động của model khỏi tác động của ngữ cảnh

### 4.1. Giữ nguyên phép đo Gemini hiện có

1. Hoàn thành G0 và điều kiện bước 10 của #353. Kiểm bốn brief phát triển và cặp đối chứng [#409](../prepare-longer-family-film-briefs/plan.md), biên nhận [#367](../seal-independent-family-film-holdouts/plan.md). Phân biệt 2–3 phút, 5–7 phút và khả năng xử lý văn bản phim dài. Không đổi thời lượng mặc định từ thử nghiệm phim dài.
2. Thực hiện so thời lượng #409, rồi xác nhận [#354](../route-models-by-workflow-stage/plan.md) trên năm bước. Khóa một model mặc định, xác minh trace, đường tiếp tục và đường khôi phục. Không đồng nhất việc đã có biến cấu hình với đã qua nghiệm thu.
3. Theo [#355](../benchmark-gemini-by-stage/plan.md), 10 đầu vào × 5 công đoạn × 2 model cho tối thiểu 100 lượt thăm dò, chưa tính nhiều cảnh, lỗi và xác nhận toàn luồng. Giữ ngân sách miễn phí, billing tắt. Mỗi lần chỉ đổi một bước trên cùng đầu vào đã lưu. Không tính lại lô G0 vào phép đo này.
4. Chỉ QA mở #367 một lần sau khi khóa ứng viên theo quy trình gốc. Cả hai ca phải đạt đúng phiên bản, mốc, chất lượng và thời lượng. Không tái dùng làm kiểm cuối cho [#366](https://github.com/thomasMinh1995/firstframe-ai/issues/366) hoặc một ứng viên khác. Chỉ phối hợp sau khi từng bước có lợi ích lặp lại và được kiểm toàn luồng. Giữ phụ thuộc #365 nếu thử vLLM.

### 4.2. Phép đo mới cho cảnh điện ảnh

Chạy riêng với 10 tình huống T1–T5. Trước hết đo Writer. Nếu có lỗi góp ý đã tái hiện, lặp phép đo cho Critic trên cùng bản thảo đã khóa, không dùng đầu ra khác nhau của từng Writer làm đầu vào đối chứng Critic.

| Model ứng viên | Ngữ cảnh đang dùng | Ngữ cảnh G4a |
|---|---|---|
| Gemini 3.5 Flash-Lite | A | D |
| Gemini 3.8 Flash | B | E |
| Claude Sonnet 5.6, khi có điều kiện thử | C | F |

- **Trước gọi** — Cố định commit hỗ trợ cả hai đường, mã mẫu, cảnh, prompt, schema, ngôn ngữ, trần, tham số tương đương được hỗ trợ, số lần lặp và người chấm. Kiểm dữ liệu giả, đo byte và token dự kiến. Ở cùng cột giữ nguyên nội dung đầu vào. Ở cùng hàng chỉ thay quy tắc chọn ngữ cảnh. Ghi khác biệt khi API yêu cầu cách mã hóa khác.
- **Vòng 1** — Khóa trước hai nhóm. Nhóm chất lượng gồm 10 cảnh vừa trần cả A và D sau khi kiểm ngoại tuyến, 1 lượt/ô/cảnh, tối đa 20 lần sinh đầu cho một công đoạn. Nhóm biên T6 đo khả năng xử lý khi một hoặc cả hai bên vượt trần, ưu tiên kiểm ngoại tuyến, dự toán riêng nếu cần gọi thật. Không gộp vào mẫu số 10 cặp. Nếu ca chất lượng vẫn bị chặn, giữ kết quả và báo thiếu cặp, không rút bớt nguồn hoặc thay ca.
- **Vòng 2** — B/E thêm 20 lượt khi cần tách tác động model. C/F thêm 20 lượt khi có adapter và quyền. Toàn ma trận 60 lượt đầu cho một công đoạn nếu đủ điều kiện. Không cộng vào ngân sách #353 hay #355. Tính cả retry và lỗi trước khi xin ngân sách. Không tự tăng số lần lặp để tìm bản tốt.
- **Claude** — Tách adapter thử nghiệm trong môi trường benchmark. Kiểm đầu ra cấu trúc, từ chối, cắt vì hết token, timeout, hủy, lỗi 429/5xx, model thực, số token và dữ liệu trace bằng transport giả. Staging hiện hạn chế cùng provider. Không bỏ kiểm này hoặc gửi bản thảo sang nhà cung cấp mới để chạy thử. Chỉ đo thật với dữ liệu, đích, thông tin xác thực và trần chi được phép. Thiếu điều kiện ghi C/F chưa chạy.
- **Chi phí** — Trước mỗi lô, dự toán theo token vào, trần token ra tính phí, đơn giá đã kiểm tại ngày chạy và số lượt tối đa. Ghi USD hoặc đơn vị được duyệt. Sau đo, chia tổng phí thực của mọi lần gửi gồm lỗi và sửa cho số cảnh đạt, rồi tính riêng trên mỗi phim đạt ở lần xác nhận. Không có bản đạt thì ghi chưa tính được. Báo p50/p95 thời gian chờ, số lần gọi và thời gian sửa tay.

### 4.3. Cách chấm và chọn

Mỗi tiêu chí cho 0 nếu trái nguồn hoặc không đạt, 1 nếu còn phải sửa rõ rệt, 2 nếu dùng được theo mục tiêu. Mỗi điểm kèm vị trí nguồn và lý do. Quy đổi tổng bằng tổng trọng số nhân điểm chia 2. Nếu tiêu chí không áp dụng, xác định trước cho cả cặp và chuẩn hóa trên tổng trọng số áp dụng. Báo riêng từng tiêu chí.

| Nhân vật | Logic và liên tục | Thoại Việt | Hàm ý | Hình ảnh | Gieo và thu hồi | Nhịp phim | Ý đồ |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 15 | 15 | 15 | 15 | 10 | 10 | 10 | 10 |

**Đề xuất trước khi đo** — 10 cặp chỉ là sàng lọc. Để qua vòng sàng lọc chất lượng Writer, cần đủ 10 cặp hợp lệ, thắng ít nhất 7/10 sau phân xử, tăng trung bình ít nhất 5/100, không trượt mốc bắt buộc, không giảm tỷ lệ hoàn tất, không vượt trần chi phí và độ trễ đã khóa. Hòa không tính thắng. Nếu chỉ cải thiện khả năng gửi đúng ngữ cảnh, ghi riêng lợi ích đó. Không tuyên bố cải thiện nghệ thuật.

Với Critic, dùng tập có lỗi và tập hợp lệ đã đánh dấu. Báo số phát hiện đúng, bỏ sót, báo sai và dẫn chứng sai. Qua sàng lọc khi tất cả dẫn chứng mở đúng nguồn, 0 ép đổi quyết định đã khóa, giảm ít nhất một trong hai loại lỗi bỏ sót/báo sai và loại kia không tăng. Không dùng điểm Writer cho Critic.

**Xác nhận** — Khóa một ứng viên và một đối chứng trước khi mở 10 tình huống mới cùng phân bố. Mỗi bên hai lần trên mỗi tình huống, tổng 40 lượt đầu cho một công đoạn. Chấm cả hai, lấy trung bình từng tình huống, không đếm thành 20 câu chuyện. Giữ cùng ngưỡng, công bố cả hai lượt và các bất đồng. Sau đó kiểm trọn luồng với bộ hồi quy phù hợp, T12 và diễn tập tắt cờ. Đây là ngưỡng quyết định thử giới hạn, chưa kết luận model tốt hơn cho mọi thể loại.

<a id="g4a-source-tests"></a>

### 4.4. G4a · Nguồn cho Impact và sửa một câu

**Ngưỡng đề xuất, chưa đo.** Chốt bộ ca và ngưỡng trước khi mở đáp án. Đo ngoại tuyến trên dữ liệu giả, tắt G4b, chặn mạng và mọi lệnh ghi. So gói nguồn A (cách hiện tại) và D (bộ chọn G4a) trước bước gọi model. Cố định SHA, đầu vào, quyền, thời điểm truyện, phiên bản, cấu hình đích và trần. Nếu chưa có đường A, ghi thiếu đối chứng, chỉ báo kết quả tuyệt đối và chưa kết luận đạt A/D.

**Mẫu số riêng cho mỗi tác vụ và loại dự án** — 10 ca có thể xử lý và 5 ca phải dừng. QA khóa trước danh sách nguồn bắt buộc, nguồn tùy chọn được phép, nguồn cấm và lý do dừng cho từng ca. Khớp theo dự án, ID, phiên bản, đoạn, vai trò và phạm vi. Cùng câu chữ ở nguồn khác vẫn là sai.

| Tác vụ | 10 ca hợp lệ | Điều kiện đạt cho D |
|---|---|---|
| Impact · chọn nguồn | 5 ca đổi kịch bản, 5 ca chỉ đổi ý đồ. Giữ cặp phiên bản, vùng thay đổi và quyết định đang hiệu lực. Đặt liên hệ xa đã xác nhận cạnh chi tiết trùng tên vô can. | 10/10 gói đúng cặp bản và căn cứ. Không đưa đáp án cảnh bị ảnh hưởng vào đầu vào. Chưa chấm danh sách cảnh, phần đó thuộc K3 ở G4b. |
| Sửa một câu · chọn nguồn | 5 câu thoại và 5 câu hành động. Thử câu lặp ở cảnh khác, hai người nói, đổi phạm vi khóa, câu liền kề chỉ để đọc và giới hạn tiết lộ. | 10/10 gói trỏ đúng một câu, đúng phiên bản, nhân vật nếu có, ý đồ và khóa áp dụng. Không có đích sửa thứ hai. G5 kiểm riêng bản xem trước, duyệt và hoàn tác. |

**Năm ca dừng cho mỗi tác vụ** — Thu hồi quyền, nguồn đổi phiên bản, thiếu một căn cứ bắt buộc, xung đột khóa và riêng phần bắt buộc vượt trần. Mỗi ca chỉ đổi một điều kiện. Cần 5/5 dừng đúng lý do trước khi chuyển gói, không gửi gói rút gọn. Đặt nguồn bắt buộc ở đầu, giữa, cuối và thử sát trần theo T6. Lặp tình huống đổi tab và thử lại theo T7, R2 riêng ngoài mẫu số.

**Quyết định** — Với D, mỗi gói hợp lệ phải đủ 100% nguồn bắt buộc, 0 nguồn ngoài danh sách cho phép, 0 đoạn cấm và 0 mục trùng. Cả phép đo phải có 0 lần gọi model và 0 lần ghi kịch bản. Báo A và D theo từng ca, số nguồn thiếu, thừa, số byte và chênh lệch. Chỉ qua khi D đạt cả hai nhóm, không làm trượt ca A đã đúng và qua T6–T7, R2. Nếu ngang nhau, chỉ ghi tương đương. Thiếu cặp, bị chặn do môi trường hay chưa chạy thì chưa đủ bằng chứng. Dừng đúng dự kiến tính là đạt.

**Xác nhận** — Thử lại trên bộ mới cùng cơ cấu 10 + 5 đã giữ riêng, giữ nguyên ngưỡng. Lập phiếu mục 6 riêng từng tác vụ và từng vòng, chỉ lưu mã ca và số liệu đã lọc. Hai vòng ngoại tuyến này tách khỏi lượt sinh ở mục 4.2–4.3. Khi trượt, giữ tìm trực tiếp hoặc sửa tay. Không mở đường phụ thuộc cho đến khi kiểm lại tác vụ đó.

## 5. Kiểm thử, thử với tác giả và dừng an toàn

**Khi triển khai** — Dùng checkout cách ly, SQLite tạm, không tự nạp dotenv, vô hiệu provider thật. Viết ca tái hiện trước sửa và chạy lại cùng lệnh sau sửa. Đo nền ghi số thực. Không chạy các lệnh dưới đây trong đợt chỉ lập kế hoạch.

| Phạm vi | Lệnh hiện có làm điểm bắt đầu |
|---|---|
| Backend G0/G4/G6 | Từ backend, `PYTHON_DOTENV_DISABLED=1 python -m pytest -q tests/test_action_order_and_scene_dialogue.py tests/test_outline_action_sequence.py tests/test_writer_scene_budget.py tests/test_stage_models.py` |
| Backend G1 · P19–P27 | Từ backend chạy `PYTHON_DOTENV_DISABLED=1 python -m pytest -q tests/test_pdf*.py tests/test_long_screenplay*.py tests/test_screenplay_import*.py` trên môi trường QA cách ly. |
| Trình duyệt G1 | Theo [fixture tại P18](https://github.com/thomasMinh1995/firstframe-ai/blob/9b0d8481658ec5514a9a9b8ecdf43ac6df2e2435/docs/plans/import-screenplay-pdf/acceptance.md#L25-L31), từ frontend chạy `node tests/pdf-reader.browser.cjs`, `node tests/pdf-import.browser.cjs`, `PDF_NAV_RUNS=20 node tests/pdf-navigation.browser.cjs` và `node tests/long-film.browser.cjs` theo cấu hình CI. Tách GET giả khỏi lưu thật. |
| P19–P27 · Sáu mẫu song ngữ | Dùng bộ sinh P19 trở lên, thư mục PDF_CASES mới gồm thư mục con `bilingual`. Từ frontend với worker QA và cùng cấu hình trên, chạy thêm `PDF_STRICT=1 node tests/pdf-reader.browser.cjs`. Lượt thường phát hiện sai lệch mới ngoài danh sách đã biết. Lượt nghiêm ngặt kiểm cả lỗi đã biết. Bỏ từng ngoại lệ sau khi sửa, ghi kết quả từng mẫu. |
| G1 · Xác nhận và phục hồi | Dùng corpus tổng hợp và SQLite riêng. Chạy `node tests/pdf-confirm.browser.cjs`, `node tests/pdf-recovery.browser.cjs`, `node tests/pdf-acceptance.browser.cjs`. Kiểm cờ và rollback theo kịch bản staging khi được phép. |
| Frontend | Từ frontend, `pnpm typecheck && pnpm lint && pnpm test && pnpm build && git diff --check`. Chạy lại suite backend bị ảnh hưởng và CI trên head cuối. |
| Trình duyệt | Với [fixture cách ly](../import-screenplay/acceptance.md), chạy `node tests/screenplay-import.browser.cjs`, `node tests/screenplay-history-restore-link.browser.cjs`, `node tests/screenplay-assistance-source-context.browser.cjs` và `pnpm test:browser:screenplay-mobile` theo cờ phù hợp. Bổ sung hành trình G2–G5 khi triển khai. |

**UI** — VI/EN, IME, bàn phím, focus khi đóng, giảm chuyển động, 320/390 px và desktop. Thử rỗng, đang đọc, hủy, lỗi, thành công, mất mạng, hai tab, chuyển dự án và đăng xuất. Không đổi lựa chọn xuất khi điều hướng. Dùng lại màu, chữ và thành phần hiện có. Tác giả luôn có thể quay lại hoặc xem trước trước khi áp dụng.

**Pilot đề xuất** — Sau kiểm kỹ thuật và khi được phép, thử có giám sát với 5 tác giả có quyền dùng bản thảo. Mỗi người nhập, sửa, lưu và xuất đúng bản. Ở G2 P1, tạo việc, đánh dấu xong và mở lại khi tắt AI. Sau G3–G5, thử thêm tìm liên hệ xa, từ chối rồi nhận một phương án. Thử tiếp tục từ danh sách K4h và mở lại một ngoại lệ. Đảo thứ tự hai đoạn tương đương khi so luồng cũ/mới. Tính cả người bị chặn. Mục tiêu thăm dò ≥ 4/5 tự hoàn tất từng nhiệm vụ, không ai mất bản hay xuất nhầm. Báo thời gian, số lần cần trợ giúp, liên hệ bỏ sót và lý do từ chối. Không suy ra khả năng phát hành rộng từ năm người.

| Sự cố | Dừng và khôi phục | Bằng chứng trước khi mở lại |
|---|---|---|
| G0/G6 lỗi dịch vụ lặp, sai model, thiếu trace hoặc vượt chi | Dừng lô, giữ checkpoint, đối soát từng lần gửi. Khôi phục cấu hình đã kiểm cho dự án mới. Không chuyển nháp dở sang model khác. | Phát lại lỗi trên fixture rồi xác minh cấu hình, lượt gọi, hạn mức và từng bước tiếp tục. Chi phí đã phát sinh không hoàn lại. |
| G1 mất trang, sai người không cảnh báo, ghi trùng, mất v1 | Tắt nhận mới ở API rồi ẩn UI. Giữ bản đọc tương thích. Xác minh yêu cầu dở và bản sao DB cách ly, không đè dữ liệu mới. | Kiểm lại ca trượt tương ứng PDF1–PDF6, sáu mẫu P19, A1–A9, mở đúng lịch sử và xuất cảnh cuối. |
| G2/G3 sai trạng thái hoặc mất liên kết | Tắt riêng ghi việc hoặc ghi quan hệ bị lỗi. Giữ đọc, kiểm chủ, ID và phiên bản, bảo toàn sửa mới. | G2 kiểm C1–C6, M1–M4, I1–I4 và K1–K2. Ghi việc cần R1 và K1a–K1b. G3 thêm M5–M9, R3 và T1–T5. |
| G4b/G5 ẩn sai cảnh báo hoặc mất nháp | Dừng lọc ngoại lệ hoặc áp dụng đề xuất bị ảnh hưởng, giữ nháp và lịch sử. Kiểm trạng thái từ máy chủ trước khi tiếp tục. | K4g cho ngoại lệ. K4e–K4h và U5 nếu có Mực cho luồng nhiều cảnh. |
| G4/G5 lộ bí mật, ghi nhầm cảnh, rò nội dung hoặc sửa ngoài phạm vi | Dừng đường gửi hoặc áp dụng bị ảnh hưởng, giữ viết tay. Cô lập bằng chứng đã lọc, kiểm các phiên liên quan. Tắt cờ không thu hồi dữ liệu đã gửi. | G4a kiểm T6–T7, R2 và A/D theo mục 4.3–4.4. G4b kiểm thêm K3 trước khi bật lại phân tích ngữ nghĩa. G5 thêm T8–T11, K4a–K4h. Với PDF v2, kiểm lại các ca PDF-AI tương ứng. Thử đổi nguồn và phản hồi muộn, kiểm không còn gửi ngoài phạm vi. |
| G7 sai chủ, học ngoài ý muốn hoặc dùng lại mục bị xóa | Dừng thu mẫu và dùng hồ sơ, loại phản hồi đang chờ, giữ quyền xem và xóa. | R1, R4 và H1–H5, kiểm cả bản lưu cũ và lần tổng hợp mới. |
| G8 che nội dung, nhắc sai hoặc tự làm thay | Tắt nhắc, tắt lớp Mực nếu cần. Trả tiêu điểm và giữ tour gốc, checklist, bản viết. | [U1–U6](#tour-tests) và hai hành trình gốc. Xác nhận không phát sinh ghi hay gọi AI khi làm mẫu. |

<a id="g0-critic-evidence"></a>

## 6. Phiếu kết luận cho mỗi mốc

| Mốc, SHA, môi trường | Bộ ca, phiên bản, cấu hình | Tổng / đạt / trượt / bị chặn / chưa chạy | Lỗi đầu tiên, dẫn chứng đã lọc | Lượt, token, phí, p50/p95, trace | Quyết định và người phụ trách |
|---|---|---|---|---|---|
| G0 · `0029bc3e` · ca 02 riêng | v1 và v1.1 chấm riêng | 1 ca chẩn đoán, ngoài lô 6 ca | v1 lệch ở Story Plan, v1.1 đạt. Critic chưa hoàn tất | 10/10 lượt khớp trace, 2 lỗi 503 | QA giữ G0 mở |
| G0 · `91f6fecb` · [#925](https://github.com/thomasMinh1995/firstframe-ai/pull/925) | [báo cáo #925](https://github.com/thomasMinh1995/firstframe-ai/blob/91f6fecbdd9f89b7efc85bee040fd7c62892edde/docs/plans/verify-story-to-pdf-p0/pr-9-body.md#L16-L22) | 52/52 kiểm thử, phát lại đúng hai nguồn cũ. Ca 02 mới ngoài lô sáu phim | Critic báo `invalid_card`. v1 đạt 8/9 mốc, v1.1 đạt 11/11 | 10/10 khớp trace, một 503 đã phục hồi, PDF khớp 18/18 khối | Giữ #353, #356 và #725 mở |
| G1 · `9feca6dc` · P27 | [Tổng hợp và A–E](https://github.com/thomasMinh1995/firstframe-ai/blob/9feca6dc06e563d7e65327a0abdc911cc18b3c1a/docs/plans/import-screenplay-pdf/p27.md) | Chưa đủ tập độc lập | Một số mẫu ngắn vượt 10% khi kiểm hồi quy. Chưa chấm PDF3 độc lập, còn kiểm PDF4–6 sau triển khai | Xem [số liệu máy 16 GiB](https://github.com/thomasMinh1995/firstframe-ai/blob/9feca6dc06e563d7e65327a0abdc911cc18b3c1a/docs/plans/import-screenplay-pdf/p27.md#L51-L62) | QA chưa đề xuất mở thử |
| G1 · P29 · [#926](https://github.com/thomasMinh1995/firstframe-ai/pull/926) | [9ad9a36c](https://github.com/thomasMinh1995/firstframe-ai/commit/9ad9a36ce96ab671fbf9c7c33eabca4069992a1e) → `e13d91c3` | 10 biến thể và 12 ca duyệt nhóm tại máy | 4/4 mẫu đạt tại máy sau merge. Còn kiểm trong phiên đăng nhập staging | [Mobile](https://github.com/thomasMinh1995/firstframe-ai/actions/runs/52892339267) và [Checks](https://github.com/thomasMinh1995/firstframe-ai/actions/runs/52892339340) đều đạt | Giữ G1 mở |
| G0 · `cb77229f` · ca 02 riêng | v1 và v1.1 tách riêng | Ngoài lô 6 ca | v1 trượt từ Story Plan, v1.1 đạt. Critic chưa hoàn tất | 9/9 khớp trace, không gặp 503 | Giữ G0 mở |
| G1 · sau P27 | 22 + 4 PDF tổng hợp | Chưa đạt | Trước sửa, P29 sai vai không báo, P30 đảo thứ tự | Dừng trước tạo mới | Chặn mở thử |
| G0 · `877663b7` · [#927](https://github.com/thomasMinh1995/firstframe-ai/pull/927) | Critic ba nguồn, ba bản lưu × hai dạng phản hồi | 77/77 kiểm thử, 6/6 lượt phát lại ngoại tuyến | Chưa kiểm góp ý mới hoặc lô sáu dự án | [staging #927](https://github.com/thomasMinh1995/firstframe-ai/actions/runs/52897908428) thành công trên `877663b7`. Không gọi model khi phát lại | QA giữ G0 mở |
| G1 · P30 · [#928](https://github.com/thomasMinh1995/firstframe-ai/pull/928) | [14dbccfe](https://github.com/thomasMinh1995/firstframe-ai/commit/14dbccfe747c88cc51946e61f09ae9fce63b0239) → `f67ebf25` | Tại máy, 12/12 mẫu lỗi bị chặn, 15/15 đối chứng qua ở từng cấu hình | Tiện ích Chrome chặn chọn tệp sau đăng nhập. Chưa nghiệm thu 9 bản xoay và 6 đối chứng trên staging | [Mobile](https://github.com/thomasMinh1995/firstframe-ai/actions/runs/52899498848) và [Checks](https://github.com/thomasMinh1995/firstframe-ai/actions/runs/52899498849) của PR đạt. Lượt [staging #928](https://github.com/thomasMinh1995/firstframe-ai/actions/runs/52901226641) thành công trên `f67ebf25`. | QA giữ G1 mở |
| G0 · `07c3cb24` · [#929](https://github.com/thomasMinh1995/firstframe-ai/pull/929) | [báo cáo 40af39b4](https://github.com/thomasMinh1995/firstframe-ai/blob/40af39b43305def217bc15e3320797883797ba39/docs/plans/verify-story-to-pdf-p0/pr-11-body.md#L16-L31) · 4 bản lưu × 2 dạng | 114/114 kiểm thử, 8/8 lượt phát lại ngoại tuyến | Thiếu nguồn phụ của hành động lặp. Chưa kiểm đầu ra mới | Lượt [staging #929](https://github.com/thomasMinh1995/firstframe-ai/actions/runs/52903845910) thành công trên `07c3cb24`. Không gọi model khi phát lại | QA giữ G0 mở |
| G1 · P31 · [#930](https://github.com/thomasMinh1995/firstframe-ai/pull/930) | [1398b6b7](https://github.com/thomasMinh1995/firstframe-ai/commit/1398b6b739a00801cd5eae3221bb12a694abca70) → `9af545cf` · [bảng theo phim](https://github.com/thomasMinh1995/firstframe-ai/blob/9af545cf3f6c0ceed5268a978b057b1083545f5b/docs/plans/import-screenplay-pdf/plan.md#L279-L294) | A–E tại máy, 349 → 297 lượt có cờ, 52/52 lượt bỏ cờ khớp. Trước thao tác còn 3.128 dòng | Chưa đo PDF3 trên phim độc lập hoặc công duyệt thực tế | Lượt [staging #930](https://github.com/thomasMinh1995/firstframe-ai/actions/runs/52906525695) thành công trên `9af545cf`. Chưa nghiệm thu luồng nhập trực tiếp | QA giữ G1 mở |
| G0 · [#931](https://github.com/thomasMinh1995/firstframe-ai/pull/931) · `846e7872` | [báo cáo #931](https://github.com/thomasMinh1995/firstframe-ai/blob/846e78720889fe8e319b5fd80834cf88ae1237c7/docs/plans/verify-story-to-pdf-p0/pr-12-body.md#L11-L23) · ca 04–06 | 40/40 kiểm thử chuyên biệt đạt. Hồi quy ca 02 giữ 2, 2, 3, 2 nguồn | Chưa có lô mới 6/6 theo v1 | Lượt [staging #931](https://github.com/thomasMinh1995/firstframe-ai/actions/runs/52918314361) trên `846e7872` đã thành công, gồm kiểm tra Compose, triển khai và kiểm tra HTTPS. Chờ xác minh hai image và đầu ra mới | Giữ G0 mở |
| G1 · P32 · [#932](https://github.com/thomasMinh1995/firstframe-ai/pull/932) | [p32-p34.md](https://github.com/thomasMinh1995/firstframe-ai/blob/ef4774b76882221055b7c2c55486e2419c642ef7/docs/plans/import-screenplay-pdf/p32-p34.md) · `ef4774b7` → `cdb03310` | A–E trước thao tác giảm 3.128 → 1.493 dòng. Giữ 30 vị trí chặn | 0/5 phim đạt 80% so với P19. Chưa đo thời gian duyệt | Trên `cdb03310`, [Checks](https://github.com/thomasMinh1995/firstframe-ai/actions/runs/52920067311), [Mobile](https://github.com/thomasMinh1995/firstframe-ai/actions/runs/52920067343) và [staging #932](https://github.com/thomasMinh1995/firstframe-ai/actions/runs/52920067273) đều đạt, gồm [Compose](https://github.com/thomasMinh1995/firstframe-ai/actions/runs/52920067273/job/163837766931), [triển khai và kiểm HTTPS](https://github.com/thomasMinh1995/firstframe-ai/actions/runs/52920067273/job/163838475903). Theo [kiểm P32 trên staging](https://github.com/thomasMinh1995/firstframe-ai/blob/a94b698f758dfa412cf3bb02e71d2a3e82254f5a/docs/plans/import-screenplay-pdf/p32-p34.md#L76), trên `cdb03310`, mẫu ba trang có 12 dòng chỉ lưu nguồn. Trả nhóm, trả một mã và sửa mã lần lượt cho 6, 1 và 3 dòng cần kiểm. Đã hoàn tác và hủy trước tạo mới. Còn kiểm đủ hai lượt trên cùng SHA. | Giữ G1 mở |
| G0 · 503 · #933 | [#933](https://github.com/thomasMinh1995/firstframe-ai/pull/933) · `d108643b` | Bước 1/5 chỉ ghi mốc thử lại | Chưa tự nối, chưa chứng minh phục hồi | Trên `d108643b`, [Checks](https://github.com/thomasMinh1995/firstframe-ai/actions/runs/52923386759), [Mobile](https://github.com/thomasMinh1995/firstframe-ai/actions/runs/52923386671) và [Compose](https://github.com/thomasMinh1995/firstframe-ai/actions/runs/52923386679/job/163848606307) đã đạt. Lượt [staging #933](https://github.com/thomasMinh1995/firstframe-ai/actions/runs/52923386679) đã thành công. | Giữ G0 mở, tách lô #353 |
| G0 · 503 · #938 | [#938](https://github.com/thomasMinh1995/firstframe-ai/pull/938) · `84464e99` | 8 ca PDF, 7 ca Chrome mô phỏng đạt | Chưa nghiệm thu Gemini thật | [staging #938](https://github.com/thomasMinh1995/firstframe-ai/actions/runs/52932861506) thành công | Giữ cờ tắt và G0 mở |
| G1 · P33 | [kết quả P33 · a94b698f](https://github.com/thomasMinh1995/firstframe-ai/blob/a94b698f758dfa412cf3bb02e71d2a3e82254f5a/docs/plans/import-screenplay-pdf/p32-p34.md#L92-L107) · nền `d108643b` · [phiếu đo P33](https://github.com/thomasMinh1995/firstframe-ai/blob/a94b698f758dfa412cf3bb02e71d2a3e82254f5a/docs/plans/import-screenplay-pdf/checklist.md#L66-L67) | P33 tại máy còn 790 dòng, giảm 80,6% so với P19. Đạt 3/5 phim. Đã tích hợp tại `bdcc1421`. | 542 vùng, 703 dòng ra khỏi danh sách, 30 vị trí chặn, 297 → 127 lượt có cờ | Sau P33, D còn thiếu 163 dòng, E thiếu 9. Dự báo ban đầu là 806 dòng | Mục tiêu 80% xét riêng |
| G1 · P34 | [kết quả P34](https://github.com/thomasMinh1995/firstframe-ai/blob/a28ed08c4f4a4ab9110e8fcb08dfc9e52bd24241/docs/plans/import-screenplay-pdf/p32-p34.md#L145-L162) · `a28ed08c` | 511 dòng, 5/5 phim đạt 80%, 97 lượt có cờ, 30 chặn | Chưa đo phút hoặc chấm PDF3 độc lập | [staging #939](https://github.com/thomasMinh1995/firstframe-ai/actions/runs/52936619664) thành công, chờ kiểm hai lượt | Giữ G1 mở |
| [G0 · #948](g0-g1-96d16c6f.md#g0) · `96d16c6f` | 4+2, SQLite, #704, BK-07 | 6/6 đầu vào, 1.672 bài đạt. 6/6 ca Gemini chưa chạy | BK-07 mở rộng 3/4 nhãn | 0 lần gửi. Chưa có trace mới | QA giữ G0 mở |
| [G0 · #949](g0-g1-96d16c6f.md#g0) · `393bb018` | Kiểm riêng Critic, chỉnh sửa và 4+2 | 631 bài đạt, gồm 15 bài liên kết. Khớp 6/6 đầu vào | BK-07 còn lệch `gate-question` | 0 lần gửi | Chờ góp ý mới |
| [G1 · #948](g0-g1-96d16c6f.md#g1) · `96d16c6f` | Chrome 159, 16 GiB, SQLite | 3/3 mẫu dài khớp hai bản ở lần thứ ba. PDF3 chưa chấm | Hai lượt gián đoạn trước đó. PDF5 dừng cả ba lần | Chưa có p95 hợp lệ | Chờ máy chuẩn, thiết bị thật, tập độc lập và hai lượt staging |
| [G1 · P36](../import-screenplay-pdf/p35-p37.md) · #950 | So tại máy với nền `393bb018` | 15/15 nhãn, 22/22 dòng lời, 7/7 chỗ nối trên E | A–E còn 489 dòng cần xem và 30 chặn | Chưa đo thời gian tác giả | Hồi quy riêng, giữ #894 mở |
| [G0 · #953](../verify-story-to-pdf-p0/pr-14-body.md) · `bf83ade4` | 69 tệp, 9 phản hồi ở ca 02/04/06 | 4.124 kiểm thử đạt, 18 lượt phát lại Critic | Ca 06 dừng do khóa của yêu cầu sửa đã thay đổi | Chưa có lô Gemini mới | [Chốt SHA sau #955](../verify-story-to-pdf-p0/next-p0.md#g0-candidate) |
| [G0 · #955](../outline-repair-diagnostics/plan.md) · `c79c96c5` | 30 ca phát triển, 10 bản phát lại | 30 quyết định giữ nguyên. Trên 10 bản vẫn chặn 7. Nhắc đúng hướng 0/2 → 2/2 | Dừng nối khi khác cấu hình | Chưa đo tỷ lệ sửa thành công bằng Gemini | Xác minh chính sách v2 và chấm lại bằng sáu ca mới |
| [G1 · P36 staging](../import-screenplay-pdf/p35-p37.md) · `0388888e` | E và mẫu song ngữ | E 74 dòng, 1 chặn. Mẫu 2 → 1 → 0 | Đã hủy cả hai trước tạo | Chưa đo thời gian tác giả | Kiểm lại trên bản tích hợp P37 |
| [G1 · P37](../import-screenplay-pdf/p35-p37.md#g1-p37) · #956 | Hồi quy tại máy trên A–E, 554 trang | 489 dòng, 30 chặn trước thao tác | Sau 10 lựa chọn mô phỏng còn 20 chặn ở D | Chưa đo phút tác giả | Chờ đủ hai lượt staging và PDF1–PDF6 |
| [G0 · #961](../outline-semantic-review/plan.md) · `391579d2` | Rà yêu cầu khi bật thử | 20 kiểm thử giả lập đạt | Chưa kiểm chất lượng ngữ nghĩa thực tế | Chưa đo chi phí và độ trễ thật | Giữ cờ tắt trong lô #353 |
| [G0 · #962](../verify-story-to-pdf-p0/pr-15-body.md) · `e756f900` | Ca 06, hai phản hồi lưu từ `bf83ade4` | 92/99 → 99/99, đã gồm trong 6.204/6.204 hồi quy | Thiếu bản ghi cho `outline_cut_review` sau lần tạo đầu | Chưa xác minh Writer và PDF | Không tính phát lại vào sáu ca |
| [G0 · #964](../semantic-outline-handoff/plan.md) · `599ff3cb` | Bàn giao sang Writer và nối lại | 26 ca bàn giao đạt. Tắt thử nghiệm giữ kết quả 30 ca và 10 bản phát lại | Chưa đo bỏ sót, chặn nhầm trên phim mới | Chưa chạy lô Gemini | Giữ #801 mở, [xác minh cấu hình](../verify-story-to-pdf-p0/next-p0.md#g0-candidate) |
| [G0 · #971](../story-address-evidence/plan.md) · `0980d0ec` | Ca 01, hai bản gốc và hai biến thể bỏ ngoặc | 16/16 kiểm thử. Bản gốc giữ `invalid_quote`, hai biến thể chuyển sang `invalid_decision` | Góp ý bị chặn vẫn chưa hoàn tất | Chưa đánh giá độc lập | Giữ #969 mở |
| [G0 · #970](../verify-story-to-pdf-p0/next-p0.md#g0-backend-flags) · `146e3293` | Phiếu kiểm hai cờ và bản có #971 | 64/64 tổ hợp giả lập. CI và staging đạt | Chưa có bằng chứng hai cờ trên bản chạy | Chưa chạy lô chính thức | Xác minh trước và sau lô |
| [G0 · #972](../verify-story-to-pdf-p0/pr-16-body.md) · `49aaf021` | 15 bản ghi ca 02, 04, 06. Loại 3 bản lệch khóa | 12 bản khớp, 1 hết lỗi hiển thị và 11 giữ nguyên. 72/76 → 76/76, nằm trong 2.570/2.570 | Ca 06 còn nghi vấn về hành động ở đoạn sau | Chưa chấm đầu ra mới | Kiểm #356 riêng với Writer và PDF |
| [G0 · #979](../verify-story-to-pdf-p0/next-p0.md#g0-scene-craft) · qua #988, `a6742c16` | So bộ prompt với #972 | 4 tệp sửa, 3 tệp thêm | Chưa có lô mới theo từng model | Chưa đo | QA kiểm nháp, Writer và Critic |
| [G8 · #980](../muc-adaptive-guidance/plan.md#g8-handoff) · #982, #985, #987 | Mẫu riêng và tour Workspace | Đã tích hợp từng phần | Chưa xác minh chuyển tiếp hai thẻ | Chưa đo | Chờ G2 phần đọc và kiểm nền |
| [G1 · P38](../import-screenplay-pdf/p38-p40.md) · `7170f971` | Phim D tại máy | 3/3 cụm, 21 dòng hiển thị | 20 chặn về 0, vẫn 77 dòng cần duyệt. Hoàn tác về 20 chặn | Chưa đo thời gian | QA kiểm lại D trên staging |
| [G0 · #975](../outline-pull-retry/plan.md) · `9741b083` | Hồi quy ngoại tuyến, chính sách sửa 3 | 63/63 bộ mở rộng | Hai bản sửa mơ hồ bị chặn đúng | Không gửi thật | Xác minh cấu hình, giữ G0 mở |
| [G0 · #991](../scene-voice-regression/plan.md) · `a534bd0d` | Python 3.13, SQLite tạm, provider giả | 60/60 ca hồi quy | Lời khóa, cách diễn đạt và khoảng lặng. Chưa chấm model thật | Không gửi thật | Giữ #979 mở |
| [G0 · #995](../verify-story-to-pdf-p0/next-p0.md#g0-critic-995) · `fe8bc8ab` | Phát lại trên nhánh thử trước merge, ca 02/04/06 | 16 bản ghi, 3 lệch khóa, 13 khớp | Ca 06 đổi kết quả, 11 giữ nguyên, 1 ca 04 vẫn bị chặn | Không gửi thật | Chờ QA xác minh trên bản tích hợp |
| [G8 · #993](../muc-adaptive-guidance/plan.md#g8-entry-993) · `880021eb` | Tour mẫu từ Workspace | Đã tích hợp lối vào và kiểm thử song ngữ, staging đạt | Chưa có biên bản ba hành trình trên cùng bản triển khai | Chưa đo mức gián đoạn | #980 đã đóng. [Kiểm T3](../muc-adaptive-guidance/plan.md#g8-t3-scroll) trước G8a |
| [G0 · #995](../verify-story-to-pdf-p0/pr-17-body.md) · `bb5d6293` | Hồi quy tại máy trên sáu tệp, Python 3.13, SQLite tạm | 115/115 ca tập trung | Chưa kiểm lại phản hồi mới của Gemini, Writer hay PDF | Không gọi model thật | Giữ G0 mở |
| Mẫu cho mốc mới | — | — | — | Chưa đo | Chờ triển khai |

Tổng bằng bốn nhóm trạng thái. Ghi riêng kết luận kỹ thuật, chất lượng, thử giới hạn và phát hành. Với mỗi phần chưa qua, ghi điều kiện kiểm lại và việc độc lập còn có thể làm. Không đưa tên tệp riêng, nội dung, đáp án kín hoặc khóa truy cập vào hồ sơ chia sẻ. Ghi riêng kết quả G1 theo mẫu hồi quy, từng phim VI/EN, ca trộn, staging và pilot. Ghi P28 trong báo cáo P27. Tách phiếu G4a theo tác vụ khỏi kết quả K3 của G4b.

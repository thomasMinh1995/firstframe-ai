# Nhập trực tiếp kịch bản phim điện ảnh từ PDF

**[P44–P46](p44-p46.md)** · P43 còn 486/30 khi vừa nhập và 468/20 sau lựa chọn thử. [Khảo sát P44](p44-p46.md#p44-result) giữ P41 do mất dấu hiệu thoại đồng thời. [P45](p44-p46.md#p45-result) loại cả 9 ứng viên, giữ P40/P42. P46 đo công duyệt, báo riêng kỹ thuật và G1. [Theo dõi](checklist.md#g1-p44-p46).

**[P41–P43](p41-p43.md)** · Trên staging `3c1f4759` sau P40, A–E còn 489 dòng cần duyệt trước thao tác và 471 sau các lựa chọn thử. D còn 20 chặn. P41 hiển thị thứ tự và vai ở hai cột. P42 chỉ thử chuyển sau khi duyệt dòng thường. P43 bỏ ba cờ chuyển cảnh đã đối chiếu với nguồn.

**[P38–P40](p38-p40.md)** · #977 đã qua staging tại `7170f971`. [P38 bắt buộc cho G1](checklist.md#g1-p38), còn chờ đối chiếu D. P39 (#996) và P40 (#1006) thuộc P1, đã vào dev. [Đối chiếu A–E](p38-p40.md#g1-p39-p40) và [kiểm lại trên bản chọn](checklist.md#g1-p39-p40-check). Đối chiếu hai cột ngay trong màn duyệt, giữ riêng thông tin đầu phim và kiểm tra điều kiện duyệt chung tên với lời qua trang. Giữ nguyên 489 dòng cần duyệt ban đầu trên A–E.

**[G1 · Nghiệm thu từng phần](../feature-film-screenwriting/g0-g1-96d16c6f.md#g1)** · Trên #948, 216 bài backend và 63 bộ frontend qua. Còn thiếu bộ phim độc lập, p95 hợp lệ, kiểm khôi phục và hai lượt trên cùng SHA staging. [P35–P37](p35-p37.md#g1-p37) đã vào dev. Staging P36 đã kiểm E và mẫu song ngữ trước tạo. P37 trên máy còn 20 chặn ở D sau mô phỏng. A–E giảm từ 511 xuống 489 dòng cần duyệt sau P36, vẫn có 30 chặn trước thao tác. Giữ #894 mở và cờ nhập PDF mặc định tắt.

**[P35–P37](p35-p37.md#g1-p37)** · P35 giữ cảnh báo vai sau khi xác nhận thứ tự. P36 nhận tên có chú thích. P37 cho duyệt chỉ dẫn đầu phim và cụm OMITTED trống. Giữ mục tiêu giảm ít nhất 80% số dòng cần duyệt từng phim trước thao tác.

**[P32–P34](p32-p34.md) · P33 đã kiểm đến bản xem cuối, P34 đã tích hợp** · [#934](https://github.com/thomasMinh1995/firstframe-ai/pull/934) đã vào [dev bdcc1421](https://github.com/thomasMinh1995/firstframe-ai/commit/bdcc1421137d30b5fd9a5140b935a41dc0525302). Trước thao tác, P32 còn 1.493 dòng, P33 còn 790, P34 còn 511. So với P19, cả năm phim giảm ít nhất 80%. D sát ngưỡng nhất với 77/82 dòng. [#939](https://github.com/thomasMinh1995/firstframe-ai/pull/939) đã vào [dev a28ed08c](https://github.com/thomasMinh1995/firstframe-ai/commit/a28ed08c4f4a4ab9110e8fcb08dfc9e52bd24241). [staging #939](https://github.com/thomasMinh1995/firstframe-ai/actions/runs/52936619664) thành công. [G1](p19-p28.md) còn chờ PDF1–PDF6, phim dài VI/EN độc lập và hai lượt cùng SHA, gồm an toàn P32, hồi quy P33–P34 và P35–P38. Xem [bảng đo](p32-p34.md#kết-quả-p34-trước-thao-tác).

**Trạng thái** · Đề xuất kỹ thuật và nghiệm thu tại checkout `9eaeb0b72f8e009b3056bd621e5cae3f83701349`. P01–P18 đã tích hợp trên dev. Xem [P19–P28 · VI/EN](p19-p28.md). Xem [kết quả kỹ thuật](acceptance.md). Chưa đủ đánh giá độc lập để phát hành. Kế thừa [luồng nhập hiện có](../import-screenplay/plan.md) và [nghiệm thu A1–A9](../import-screenplay/acceptance.md). Các hạn mức, lịch, cờ mới và ngưỡng bên dưới là đề xuất cần chốt trước khi chạy thử. [Checklist và phiếu đo](checklist.md).

## 1. Kết quả tác giả cần

Từ **Đổi hoặc tạo dự án → Nhập kịch bản**, chọn một PDF có lớp chữ tiếng Việt hoặc Anh, đối chiếu với trang gốc, sửa cách đọc và xác nhận một lần. Toàn bộ phim nằm trong một dự án mới, một dàn cảnh, một v1. Có thể tìm cảnh bất kỳ, sửa thoại, lưu, mở lại và xuất đúng phiên bản. Tác giả không cần chuyển mã, chèn dòng trắng, chia tệp hay có khóa AI.

**Ca quyết định** · Tệp 115 trang đã thử tại máy. Đối chiếu cả trang bìa và trang cuối. Đếm cảnh, lượt thoại và người nói bằng bản đánh dấu độc lập trước khi đánh giá. Không lấy số cảnh từ bộ phân tích làm đáp án.

| Quan sát local trước P01 | Hệ quả cho thiết kế |
|---|---|
| Hộp chọn chỉ nhận TXT và Fountain. PDF hiển thị đúng nhưng trích chữ bị sai dấu, có VNI-Couri và CourierFinalDraft. | Đọc theo từng vùng chữ và so với trang hiển thị. |
| Bỏ bìa để chẩn đoán, văn bản thô cho 93 cảnh và 1.745 khối. Sau chuyển mã thử, giao diện báo 94 cảnh, 10 lượt thoại, 1.279 mục cần xem. | Đây là hai đầu vào khác nhau. Chưa biết số đúng. Phải đo riêng mất chữ, lỗi bố cục và lỗi gán vai. |
| Đoạn hai cảnh mất dòng trống cho 0 lượt thoại. Chèn lại một dòng trước tên thì có 1 lượt và đến được xem trước. | Kiểm hồi quy từ PDF gốc, giữ tọa độ và khoảng cách dọc. Không phụ thuộc dòng trống. |
| Thử nghiệm dừng trước POST, phiên local dùng danh sách dự án giả. | Cần chứng minh vòng đời lưu thật trên DB riêng. Không suy ra khả năng lưu từ màn xem trước. |

**Phạm vi đầu** · PDF có lớp chữ trích xuất được, kể cả tệp trộn Unicode và VNI. Bìa, chú thích và số trang được kiểm kê dù không đưa vào thân phim. Không hứa tái tạo nguyên bố cục khi xuất. PDF ảnh, trang có chữ chỉ dưới dạng ảnh hoặc bảng mã chưa giải được phải hiện rõ trang bị ảnh hưởng. Cho nhập lại nội dung trang bằng tay, đối chiếu và xác nhận hoặc dừng. Tách OCR tự động thành nhánh tiếp theo nếu khảo sát thấy nhu cầu. Không tự gửi tệp cho dịch vụ OCR hoặc model.

**Tiến độ · [P29–P31](p29-p31.md)** · Giữ đúng người nói khi đổi khổ trang, báo trang xoay ngay khi xem trước, sau đó đo hiệu quả giảm cảnh báo dư trên cùng PDF trước thao tác. Báo riêng VI và EN, không đặt số lượt tối thiểu phải giảm cho từng ngôn ngữ. [#926](https://github.com/thomasMinh1995/firstframe-ai/pull/926) đã vào [dev e13d91c3](https://github.com/thomasMinh1995/firstframe-ai/commit/e13d91c3fd4547146e8d90837d1908917beb68dd). [Staging #926](https://github.com/thomasMinh1995/firstframe-ai/actions/runs/52894399446/job/163754596786) thành công. Sau khi tích hợp, 4/4 mẫu đổi khổ đạt tại máy. P30 ở `65807a62` chặn đúng 12/12 mẫu lỗi, cho qua 15/15 đối chứng tại máy. Mobile chạy lại đạt 62/62. Sau khi nhận #927, P30 tại `4067bf64` qua 24 mẫu PDF tại máy. [#928](https://github.com/thomasMinh1995/firstframe-ai/pull/928) đã vào [dev f67ebf25](https://github.com/thomasMinh1995/firstframe-ai/commit/f67ebf25283139fc1cee6516381ed00dab1c7164). Lượt [staging #928](https://github.com/thomasMinh1995/firstframe-ai/actions/runs/52901226641) thành công trên `f67ebf25`. P31 [#930](https://github.com/thomasMinh1995/firstframe-ai/pull/930) đã vào [dev 9af545cf](https://github.com/thomasMinh1995/firstframe-ai/commit/9af545cf3f6c0ceed5268a978b057b1083545f5b). Lượt [staging #930](https://github.com/thomasMinh1995/firstframe-ai/actions/runs/52906525695) thành công trên `9af545cf`. Trên A–E tại máy, số lượt có cờ giảm 349 → 297. G1 còn chờ hai lượt trên cùng SHA staging có P38 (#977). Kiểm P29–P31, an toàn P32, hồi quy P33–P34 và P35–P38 trước tạo mới, sau đó kiểm toàn trình và chấm PDF3 độc lập. Xem [phiếu kiểm](../feature-film-screenwriting/acceptance.md#pdf-layout-gate).

**Cập nhật 31/12/2026** · [Lộ trình P19–P28](p19-p28.md) thuộc [G1](../feature-film-screenwriting/plan.md). P01–P24 và [P26 #920](https://github.com/thomasMinh1995/firstframe-ai/pull/920) đã vào [dev 45c5ccb7](https://github.com/thomasMinh1995/firstframe-ai/commit/45c5ccb756657ace9fed3e5dc7e6225799705bfa). [P23](p19-p28.md#p23-results) đạt 6/6 mẫu ngắn. [P26](p19-p28.md#p26-results) hỗ trợ đọc bản tạm và duyệt theo nhóm. [P25 #921](https://github.com/thomasMinh1995/firstframe-ai/pull/921) đã vào [dev 015042d1](https://github.com/thomasMinh1995/firstframe-ai/commit/015042d19868def8d90eb55c2c4dcacc1facb985). [Kết quả P25](p19-p28.md#p25-results) là mốc hồi quy. [P27 #923](https://github.com/thomasMinh1995/firstframe-ai/pull/923) đã tích hợp tại [9feca6dc](https://github.com/thomasMinh1995/firstframe-ai/commit/9feca6dc06e563d7e65327a0abdc911cc18b3c1a). [Báo cáo P27](https://github.com/thomasMinh1995/firstframe-ai/blob/9feca6dc06e563d7e65327a0abdc911cc18b3c1a/docs/plans/import-screenplay-pdf/p27.md) ghi nhận trên 10% lượt cần xem ở các mẫu hồi quy VI-2, EN-1 và P01. PDF3 yêu cầu ≤ 10% trên từng phim dài độc lập trước thao tác. Chưa đủ dữ liệu để kết luận. [Staging #923](https://github.com/thomasMinh1995/firstframe-ai/actions/runs/52783396059/job/163378836126) đã thành công. [#924](https://github.com/thomasMinh1995/firstframe-ai/pull/924) và [#925](https://github.com/thomasMinh1995/firstframe-ai/pull/925) đã vào dev, giữ nguyên mã nhập PDF. Sau triển khai đã mở lại và xuất đúng ba dự án cũ. Còn kiểm tạo mới đầu cuối. [Nghiệm thu G1](../feature-film-screenwriting/acceptance.md#g1-after-merge) yêu cầu PDF1–PDF6 và cả hai lượt trên cùng SHA staging có P38 (#977), gồm kiểm an toàn P32, hồi quy P33–P34 và P35–P38. P28 giữ quy tắc hiện có, chưa đề xuất AI. Cờ PDF mặc định tắt.

Giữ [lịch sử tích hợp](p19-p28.md) và [bằng chứng kỹ thuật](acceptance.md) khi [đồng bộ Git](../feature-film-screenwriting/plan.md#preserve-local). Dự toán 24–37 ngày chỉ áp dụng cho P01–P18.

**Mốc đề xuất ban đầu** · Khảo sát tại checkout `9eaeb0b72f8e009b3056bd621e5cae3f83701349`. Kế thừa [luồng nhập hiện có](../import-screenplay/plan.md) và [nghiệm thu A1–A9](../import-screenplay/acceptance.md). Xem [kết quả kỹ thuật đến P17](https://github.com/thomasMinh1995/firstframe-ai/blob/9b0d8481658ec5514a9a9b8ecdf43ac6df2e2435/docs/plans/import-screenplay-pdf/acceptance.md) và [checklist nghiệm thu](checklist.md).

## 2. Các quyết định kỹ thuật

**Ưu tiên đọc trong trình duyệt.** Thử PDF.js đóng gói cùng ứng dụng trong worker, tải khi chọn PDF. Trước khi chọn phiên bản, kiểm giấy phép, cảnh báo bảo mật, kích thước bundle, CSP và khả năng lấy font, vị trí, ánh xạ ký tự trên mẫu. So sánh với kết quả trích văn bản phẳng trong cùng tập. Nếu tên font hoặc mã gốc không đủ, thử bộ đọc cục bộ thứ hai trên fixture trước khi chốt. Không buộc chuyển toàn bộ tài liệu qua VNI chỉ vì thấy tên phông. Đọc trên server sẽ thay đổi cam kết riêng tư trước xác nhận, cần quyết định sản phẩm riêng.

**Tách hai trục.** PDF là nguồn có bố cục. Dung lượng phim là thuộc tính dự án. Dùng chung quy tắc lưu dài cho dữ liệu cấu trúc, giữ đường nhập TXT/Fountain v1 hoạt động như trước. Không tách phim thành nhiều dự án hoặc tự gộp cảnh cho vừa trần. Không nới ngân sách AI theo dung lượng phim.

### 2.1. Từ trang PDF đến lời thoại

1. **Kiểm tệp.** Kiểm dung lượng trước đọc, loại thực, mở bằng parser, số trang và ngân sách giải nén, số đối tượng chữ, thời gian, bộ nhớ. Không chạy script, mở liên kết, tải tài nguyên ngoài hay xử lý tệp đính kèm. Tệp khóa, hỏng, quá giới hạn có lỗi riêng. Kết thúc worker khi hủy, đổi nguồn hoặc tài khoản. Bỏ phản hồi cũ theo mã phiên.
2. **Lập bản đồ trang.** Mỗi cụm chữ có ID ổn định trong phiên, trang, thứ tự, tọa độ đã hiệu chỉnh xoay và vùng cắt, kích cỡ, tham chiếu phông và chuỗi trước chuyển. Gom theo đường cơ sở và khoảng cách tương đối với chiều cao chữ. Tách cột và mã cảnh ngoài lề trước khi ghép từ. Đánh dấu vùng trùng, chữ ẩn, thứ tự bất thường và trang có hình mà thiếu chữ. Giữ ảnh xem trước theo nhu cầu, giải phóng trang cũ.
3. **Giải mã.** Ưu tiên chuỗi Unicode hợp lệ đã đọc đúng. Đánh giá theo phông và cụm liền kề, đối chiếu tên phông sau bỏ tiền tố subset, bảng ánh xạ nếu có, chuỗi dấu VNI đặc trưng và mức lỗi trước/sau. So khớp chuỗi dài trước, xử lý dấu bị tách qua cụm cùng phông trên cùng dòng, giữ chữ hoa, đ/Đ, ơ/ư, dấu câu và tiếng Anh. Chuẩn hóa NFC sau giải mã. Ghi phiên bản bảng chuyển, có kiểm tra quyền sử dụng. Không tự sửa chính tả hoặc chuyển lần hai. Khi tín hiệu xung đột cho so sánh **Giữ Unicode / Đọc theo VNI** tại vùng, trang hoặc nhóm cùng phông với xem trước và hoàn tác.
4. **Dựng dòng.** Ước lượng lề, độ rộng khối và khoảng cách dòng theo tài liệu và từng trang. Tách số cảnh hai mép, tiêu đề lặp, số trang, bìa, watermark thành ứng viên chỉ giữ ở nguồn, duyệt theo nhóm có liệt kê ngoại lệ. Phân biệt số trong thoại với số trang. Giữ mã cảnh như 12A để đối chiếu, dùng ID nội bộ riêng. Không xóa dòng dựa vào vị trí đơn lẻ.
5. **Phân vai theo chuỗi.** Kết hợp hình dạng tiêu đề INT./EXT., NỘI./NGOẠI., lề hành động, tên căn giữa, khối thoại hẹp, chỉ dẫn trong ngoặc, khoảng cách và vai trước/sau. Tên nhiều từ, có dấu, V.O., O.S., CONT'D và tên viết thường cần ngữ cảnh. Chữ hoa trong hành động, chuyển cảnh và tên địa điểm không đủ để gán người nói. Chỉ nối thoại qua trang nếu có bằng chứng tiếp diễn, không vượt cảnh, không tính MORE/CONT'D là nhân vật mới. Giữ xuống dòng có chủ ý. Với hai cột hoặc hai người nói đồng thời, yêu cầu duyệt từng cột và thứ tự. Không âm thầm biến chỉ dẫn diễn xuất thành câu nói.
6. **Chuyển sang editor.** Giữ vai chi tiết trong bản đồ nguồn. Với mô hình hiện chỉ có action/dialogue, cho duyệt cách biểu diễn chỉ dẫn, chuyển cảnh và song thoại. Ví dụ tách chỉ dẫn thành hành động giữa hai khối thoại có cùng tên, giữ liên kết một lượt gốc. Nếu không biểu diễn được mà vẫn bảo toàn nghĩa thì chặn và mở mục sửa. Không điền tên suy đoán cho câu thiếu người nói.
7. **Kiểm kê.** Mỗi cụm đầu vào thuộc đúng một vùng nguồn. Mỗi dòng sau giải mã ánh xạ đúng một lần sang khối hoặc phần chỉ giữ nguồn có quyết định. Theo dõi cả trang trắng và dòng bổ sung thủ công. Kiểm vùng thiếu, đảo thứ tự, ký tự thay thế, câu mất đuôi và trùng khi ghép trang. Bản đồ phủ đủ chữ trích được chưa chứng minh đọc đủ PDF, cần đối chiếu trực quan độc lập.

### 2.2. Trải nghiệm duyệt phim dài

- **Đang đọc trang n/N** → **Kiểm tra chữ** → **Duyệt cấu trúc** → **Xem bản sẽ nhập** → **Xác nhận & tạo dự án**. Cho hủy, thử lại trang lỗi, quay lại bước trước. Hiển thị riêng số trang đã đọc, cảnh, lượt thoại, vùng chưa giải mã và lỗi chặn. Nêu rõ bản nháp ở trong thẻ và dữ liệu nào sẽ lưu.
- Chọn một lượt thoại để mở đúng trang và tô vùng gốc, chọn trang để quay lại khối. Bộ lọc theo cảnh, tên, trang, loại lỗi. Cho sửa mã, vai, tên người nói, tách/gộp, ghép qua trang, khôi phục và hoàn tác. Nhóm lỗi lặp như số trang có xem trước phạm vi. Không chấp nhận hàng loạt các tên mơ hồ. Đổi phông hoặc ranh giới chỉ tính lại vùng liên quan, đánh dấu quyết định cũ bị ảnh hưởng và vô hiệu bản xem trước.
- Chỉ dựng DOM các hàng đang xem, giữ focus và vị trí khi nhảy cảnh. Phân trang ảnh, lưu thao tác hoàn tác dạng thay đổi nhỏ. Cảnh báo trước khi thoát nếu có sửa. Trên 320/390 px chuyển qua lại nguồn và kết quả tại đúng vị trí. Kiểm VI/EN, bàn phím, IME, trình đọc màn hình theo [DESIGN](../../../DESIGN.md).
- Chặn nếu thiếu trang, vượt hạn mức, gán vai chưa rõ, thay đổi chưa duyệt hoặc bản lưu không khớp. Cho xem số dòng chỉ giữ ở nguồn và trang tương ứng. Sau xác nhận mở cảnh đầu trong **Viết & sửa**, giữ dự án trước nguyên vẹn. **Xem văn bản trích từ PDF** ghi rõ nguồn lưu là chữ và số trang. Muốn xem lại hình gốc sau tải lại, chọn lại đúng PDF trên máy và kiểm khớp tệp trước khi tô vùng.

## 3. Hợp đồng, giới hạn và tương thích

| Lớp hiện tại | Phần phải thay và kiểm |
|---|---|
| [ImportDialog](../../../frontend/app/screenplayImport/ImportDialog.tsx), [text](../../../frontend/app/screenplayImport/text.ts), [review](../../../frontend/app/screenplayImport/review.ts), [ReviewPanel](../../../frontend/app/screenplayImport/ReviewPanel.tsx) | Giữ v1. Thêm đầu vào PDF riêng, ánh xạ trang, bỏ cắt danh sách ở 60 cho phim dài, kiểm cả tổng và từng cảnh. |
| [contract](../../../frontend/app/screenplayImport/contract.ts), [schema](../../../backend/app/api/schemas/screenplay_import.py), [validator](../../../backend/app/application/screenplay_import.py) | Tách v2 theo schema_version, format pdf, parser_version có danh sách cho phép. Mở chỉ số cảnh, khối, dòng, kiểm tham chiếu và đối chiếu bản đã duyệt. |
| [Dàn cảnh](../../../backend/app/api/schemas/scenes.py), [kịch bản](../../../backend/app/api/schemas/screenplays.py), [dự án](../../../backend/app/api/schemas/projects.py), [khởi tạo](../../../backend/app/application/import_project.py) | Đọc được phim dài trước khi cho ghi. Kiểm mục lục, nguồn dàn cảnh, trường nhân vật, ID, provenance, snapshot, lịch sử, lưu phiên bản, khôi phục và dữ liệu cũ. |
| [projectsApi](../../../frontend/app/projectsApi.ts), [ScreenplayEditor](../../../frontend/app/ScreenplayEditor.tsx), [SceneOutlineEditor](../../../frontend/app/SceneOutlineEditor.tsx) | Sửa guard nhận phản hồi, thêm cảnh/khối, định tuyến lỗi và lưu tự động. Kiểm cảnh 61, 100, cuối phim. Tách giới hạn gợi ý AI khỏi giới hạn biên tập. |
| [Request body](../../../backend/app/api/request_body.py), [route](../../../backend/app/api/routes/screenplay_imports.py), [store](../../../backend/app/application/import_store.py), [xuất PDF](../../../backend/app/application/screenplay_pdf.py) | Đo byte JSON và phản hồi qua proxy, đọc nguồn theo chủ sở hữu, một giao dịch, thử lại an toàn, kiểm đủ nội dung PDF xuất. |

**Hạn mức thử, chưa phải cam kết phát hành**

| Đại lượng | Hiện tại | Mục tiêu thử cho phim dài |
|---|---|---|
| PDF | Chưa nhận | 25 MiB, 250 trang, chỉ đọc local |
| Nguồn | TXT/Fountain 1 MiB, 200.000 ký tự, 20.000 dòng | 600.000 ký tự Unicode sau giải mã, 40.000 dòng |
| Cấu trúc | 60 cảnh, 200 khối/cảnh, 1.000 khối/phim | 300 cảnh, 500 khối/cảnh, 10.000 khối/phim |
| Bản viết | 200.000 ký tự/phim | 600.000 ký tự/phim, tiếp tục kiểm riêng độ dài trường và cảnh |
| Yêu cầu API | Mặc định 8 MiB, cần xác minh cấu hình thật | Đo JSON UTF-8 sau serialize cho nhập và sửa. Giữ trần chung. |

Các trần đồng thời có thể làm JSON vượt 8 MiB. Đo ca 115 trang và tổ hợp cực đại trước khi chốt hợp đồng. Ưu tiên lưu khoảng dòng và trang gọn, giữ tọa độ chi tiết ở máy. Nếu vẫn vượt, thử hạn mức riêng có kiểm soát theo tuyến sau đo bộ nhớ, proxy và tải đồng thời hoặc thiết kế tải từng phần có dọn phiên dở và chốt nguyên tử. Không mở ghi dài khi chưa chứng minh nhập **và lưu lần sau** qua được. Báo trước khi gửi nếu quá cỡ, không cắt ngầm.

**Dữ liệu v2 đề xuất**

- Trước xác nhận, PDF, ảnh và cụm chữ ở máy. Khi xác nhận gửi JSON gồm request_id, phiên bản parser và bộ chuyển mã, văn bản Unicode trích xuất bất biến trước sửa tay, chỉ mục trang/dòng, biến đổi được duyệt, segments, decisions, reviewed và confirmed. Với sửa tay, lưu riêng giá trị thay thế cùng phạm vi gốc, không ghi đè nguồn. Không gửi PDF nhị phân, ảnh trang, tên tệp hoặc đường dẫn máy. Nêu rõ giới hạn phục hồi vì server không có PDF để kiểm chứng phép trích.
- Backend xác thực chủ sở hữu, kiểm phiên bản, kích thước, thứ tự, phạm vi, phủ dòng, vai, người nói và quyết định. Dựng lại từ nguồn và phép sửa cho phép, so khớp reviewed rồi tạo ID server. Sai khác trả lỗi chỉ vị trí, không trả nội dung nhạy cảm. Một giao dịch cho dự án, nguồn, dàn cảnh và v1. Cùng chủ và request_id cùng nội dung trả lại đúng dự án, đổi nội dung báo xung đột. Mất phản hồi dùng **Kiểm tra kết quả nhập** trước mọi lần ghi lại.
- Phân biệt phiên bản hợp đồng và phiên bản kịch bản. Cả hợp đồng v1 và v2 đều tạo bản viết v1. Đọc dữ liệu cũ không cần chuyển đổi hàng loạt. Dùng cấu hình hạn mức do server xác định theo dự án, không tin cờ client. Mọi tuyến ghi thường, phục hồi, xuất và đọc nguồn phải hiểu dự án dài. Chặn rõ thao tác AI vượt phạm vi hỗ trợ, không tự gửi cả phim hoặc cắt mất cảnh. Kiểm tab dùng bundle cũ không ghi đè phim dài.

## 4. Thứ tự triển khai dự kiến

Ước lượng sơ bộ 24–37 ngày công kỹ thuật gồm test, chưa tính thời gian chờ review, tổ chức thử với tác giả và OCR. P01–P05 khoảng 7–11 ngày, P06–P11 khoảng 8–12 ngày, P12–P16 khoảng 7–10 ngày, P17–P18 khoảng 2–4 ngày. Đánh giá lại sau P02 và P06. Đây là ranh giới dự kiến, tách thêm nếu diff thực tế vượt trần. Mọi nhánh dưới đây dùng tiền tố `feat/` ghép với tên trong bảng, base `dev`. Thực hiện tuần tự theo số, kể cả khi một phần chỉ phụ thuộc kỹ thuật vào vài phần trước.

| PR | Tên sau tiền tố | Phạm vi và bằng chứng để qua bước | Dự toán dòng thêm + xóa |
|---|---|---|---|
| P01 | pdf-import-corpus | Fixture tự tạo và công cụ đo theo trang, cảnh, lượt. Bộ đo bắt được mất dòng, tráo người nói và nhập lặp. | 240–360 |
| P02 | pdf-import-reader | Thử và chốt thư viện, worker tự lưu trữ, giới hạn, hủy. Đọc trang xoay, font trộn, báo đúng trang lỗi, không gọi ra ngoài. | 300–450 |
| P03 | pdf-import-vni | Bảng chuyển có nguồn hợp lệ, quyết định theo cụm, kiểm hoa thường và phục hồi Unicode. | 270–420 |
| P04 | pdf-import-layout | Tọa độ → dòng, lề, cột, bìa, mã cảnh, vùng lặp. Kiểm phủ nguồn khi mất khoảng trắng. | 300–450 |
| P05 | pdf-import-dialogue | Máy trạng thái cảnh và thoại, chỉ dẫn và nối trang. Đo trên tập giữ riêng, trả vị trí cần xác nhận. | 310–460 |
| P06 | screenplay-long-budget | Fixture biên, đo JSON, DB, phiên bản và bộ nhớ. Chốt hạn mức hai phía và phương án vận chuyển trước P07. | 200–350 |
| P07 | screenplay-long-read | Backend đọc được dự án, dàn cảnh, snapshot và phiên bản dài. Giữ khóa ghi mới. Kiểm dự án cũ và giới hạn AI. | 280–440 |
| P08 | screenplay-long-client | Guard phản hồi, điều hướng dàn cảnh, editor và cảnh báo chức năng chưa hỗ trợ. Đọc dự án dài bằng fixture. | 300–450 |
| P09 | screenplay-long-edit | Lưu sửa, xung đột phiên bản, lịch sử và xuất ở cảnh cuối trên DB riêng. Đo độ tăng dữ liệu qua nhiều lượt lưu. | 300–460 |
| P10 | pdf-import-contract | Kiểu TS và schema Python v2, cờ tắt, ca chung hợp lệ/sai. V1 vẫn tuân thủ trần cũ. | 260–420 |
| P11 | pdf-import-validate | Dựng lại từ nguồn, kiểm sửa tay, phủ dòng, quyết định và sai khác preview. Từ chối không ghi. | 300–460 |
| P12 | pdf-import-commit | Route có cờ, store và đọc lại nguồn theo trang. Thử lỗi giữa giao dịch, mất phản hồi và khác tài khoản. | 300–460 |
| P13 | pdf-import-picker | Chọn PDF, tiến độ, hủy, vùng lỗi, so Unicode/VNI, xác nhận dữ liệu lưu. Không POST trước chốt. | 280–440 |
| P14 | pdf-import-review | Đối chiếu trang và khối hai chiều, sửa vai, nhóm lỗi lặp, hoàn tác và vô hiệu xác nhận cũ. | 320–460 |
| P15 | pdf-import-navigation | Danh sách dài, focus, nhảy cảnh, VI/EN, IME, mobile và kiểm độ trễ. | 250–410 |
| P16 | pdf-import-confirm | Nối xem trước, xác nhận, phục hồi yêu cầu và mở v1. Kiểm toàn hành trình bằng trình duyệt với DB riêng. | 280–440 |
| P17 | pdf-import-acceptance | Chạy bộ đo cố định, hồi quy A1–A9, lưu kết quả đã lọc và diễn tập tắt cờ. | 180–350 |
| P18 | pdf-import-staging | Nối cờ build và runtime riêng, kế hoạch smoke và rollback. Chỉ bật staging khi được giao. | 100–260 |

**Quy trình FirstFrame khi chuyển sang triển khai** · Kiểm tra lại origin/dev, main, kế hoạch đang chạy và issue liên quan. Dùng lại issue cùng phạm vi hoặc tạo khi được giao triển khai. Ghi SHA nền, quyền, nhánh đầy đủ, Refs/Closes, dự toán, lệnh và kỳ vọng trong plan và thân PR. Worktree sạch, tránh thay đổi dở. Từng PR tối đa 499 dòng thêm + xóa kể cả lockfile, fixture và docs. Nếu riêng dependency vượt trần, đánh giá cách đóng gói hợp lệ khác hoặc báo trở ngại trước khi tiếp tục. Không bỏ lockfile hoặc test để vừa trần.

Chứng minh đỏ đúng nguyên nhân trên SHA nền, xanh cùng test sau sửa. Với đo nền, ghi số thực, không tạo lỗi giả. Docs thuần ghi RED/GREEN N/A. Kiểm issue, diff, tự review, CI trên head mới nhất và lưu mốc sau từng phần. Chỉ squash khi có quyền áp dụng, đủ review và CI xanh. Xác minh commit trên dev và trạng thái main, cập nhật base sau squash trước khi mở phần phụ thuộc. Nghiệm thu kỹ thuật, quyết định mở staging và phát hành production là ba quyết định riêng.

## 5. Rủi ro cao, phát hành và khôi phục

- **Trước khi ghi dài** · Triển khai bản đọc tương thích và diễn tập đọc lại cả dữ liệu cũ lẫn mới khi tắt cờ trên bản sao cách ly. Kiểm điểm phục hồi DB, mọi thay đổi schema bổ sung phải có kiểm thử nâng cấp. Nếu chưa có bản tương thích để quay lại, giữ khóa ghi.
- **Cờ đề xuất** · Giữ cờ nhập hiện tại. Thêm `NEXT_PUBLIC_SCREENPLAY_PDF_IMPORT` cho UI và `FIRSTFRAME_SCREENPLAY_PDF_IMPORT` cho API, mặc định tắt. Chỉ nhận mới khi tính năng gốc và nhánh PDF cùng bật ở phía tương ứng. Tắt ghi mới không chặn tra yêu cầu cũ, đọc nguồn, sửa hoặc xuất phim đã nhập. Kiểm lệch phiên bản frontend/backend.
- **Thứ tự** · Fixture tổng hợp → tệp tham chiếu tại máy → staging bằng dữ liệu được phép → thử có giám sát với 5 tác giả có quyền sử dụng kịch bản. Chỉ mở rộng sau khi qua [các điều kiện nghiệm thu](checklist.md). Không dùng PDF cá nhân trên staging nếu chưa được phép riêng. Không lưu văn bản, ảnh, tên, đường dẫn, token hoặc mã nhận diện tệp trong repo, CI, log, issue, PR, checkpoint.
- **Dừng ngay** nếu mất trang, gán sai người nói không cảnh báo trong ca kiểm phát hành, lộ nguồn, tạo trùng, ghi đè, mất v1, lưu xong không mở lại được, lỗi đọc dự án cũ hoặc vượt ngân sách trên thiết bị chuẩn. Phân biệt lỗi chất lượng khi thử nghiệm và sự cố đã ghi dữ liệu.
- **Khôi phục** · Ngừng nhận PDF ở API trước, ẩn UI ở build kế tiếp. Tra các yêu cầu đang chờ theo tài khoản, không gửi lại mù. Giữ bản đọc tương thích, không quay về bản chỉ hiểu 60 cảnh. Nếu cần sửa dữ liệu, kiểm kê dự án ảnh hưởng, tạo bản sao riêng, đối chiếu v1 và các bản sau, chỉ sửa theo thẩm quyền. Không phục hồi đè DB dùng chung. Chạy lại ca lỗi, kiểm TXT/Fountain, sửa và tải lại cảnh cuối, xuất đúng phiên bản, xác nhận không phát sinh dự án thứ hai rồi mới xem xét mở lại.

### Khởi động P01 · [#894](https://github.com/thomasMinh1995/firstframe-ai/issues/894)

Nhánh `feat/pdf-import-corpus` vào dev tại `9eaeb0b72f8e009b3056bd621e5cae3f83701349`. Dự toán cập nhật 420–490 dòng gồm plan. [Lệnh và kỳ vọng đỏ → xanh](pr-1-body.md). Giữ Refs #894. Chỉ đo bằng PDF tổng hợp, chưa nghiệm thu bộ đọc thực.

Từ backend cách ly, chạy `python -m scripts.pdf_import_corpus /private/tmp/firstframe-pdf-cases` với đường dẫn mới. Mỗi PDF đi kèm JSON đáp án độc lập, vị trí trang và dòng tính từ 1. Chỉ đưa PDF vào bộ đọc. So kết quả với JSON sau khi chạy. Mẫu mô phỏng lỗi bảng ToUnicode trên phông có sẵn, chưa thay thế kiểm chứng phông VNI thật. Đo lỗi ký tự theo từng dòng đã căn vị trí, sau NFC và chuẩn hóa khoảng trắng.

### P02 · Bộ đọc PDF

`feat/pdf-import-reader` → dev tại `a2de0ba45bcb8a8ef312e522ed36c0a1b6e8bd35`, Refs #894. Dự toán cập nhật 445–495 dòng kể cả 278 dòng lockfile. [Kiểm P02](pr-2-body.md). Thử PDF.js 6.5.438 (Apache-2.0) với worker cùng origin, giới hạn số cụm và chữ khi đọc. ID font trong lớp chữ có thể là mã nội bộ. P03 cần dựa cả vào tín hiệu văn bản. Chưa nối UI.

### P03 · Giải mã VNI theo vùng

`feat/pdf-import-vni` → dev tại `afef82fd98a6dfd59501ec0d350dd405e1f829ea`, Refs #894. Dự toán 250–390 dòng. [Kiểm P03](pr-3-body.md). Dùng các cặp mã trong [bảng đối chiếu VietUnicode](https://vietunicode.sourceforge.net/charset/) để xây quy tắc riêng, không kèm phông. Giữ chuỗi gốc, đề xuất theo từng vùng, yêu cầu xem lại vùng có tín hiệu xung đột.

### P04 · Dựng dòng và lề

`feat/pdf-import-layout` → dev tại `c2eb7cb74af1db60a853c4aaa9c29a50393a738d`, Refs #894. Dự toán 240–360 dòng. [Kiểm P04](pr-4-body.md). Không lọc mất bìa, đầu trang hoặc số cảnh. Gắn vai gợi ý và giữ liên kết mọi vùng.

### P05 · Nhận diện lượt thoại

`feat/pdf-import-dialogue` → dev tại `867568638a67d0f22587504c242ef90e8b73f708`, Refs #894. Dự toán 260–390 dòng. [Kiểm P05](pr-5-body.md). Gợi ý theo vị trí, giữ nguyên chỉ dẫn và nguồn. Đánh dấu lượt qua trang thiếu bằng chứng, cột song song và tên thiếu thoại. Điểm tổng hợp không thay thế tập phim giữ riêng.

### P06 · Dung lượng phim

`feat/screenplay-long-budget` → dev tại `2f2cdc1801d9dcc0638ddbef9770eb87234f2934`, Refs #894. Dự toán 190–330 dòng. [Kiểm P06](pr-6-body.md). Đo nền riêng, không thay ngưỡng runtime. Phân biệt mô phỏng JSON và lưu thực tế.

#### Kết quả mô phỏng P06

Chạy `PYTHON_DOTENV_DISABLED=1 python -m scripts.long_screenplay_budget` từ backend cách ly. Tất cả 5 tệp SQLite tạm đọc lại khớp byte. Số liệu dưới đây tính bằng byte với JSON UTF-8 gọn, gồm nhãn và trường lặp.

| Cảnh / khối / ký tự / dòng | Nhập | Sửa | Một snapshot | Số bản | SQLite | Đỉnh Python |
|---|---:|---:|---:|---:|---:|---:|
| 60 / 1.000 / 100.000 / 3.000 ASCII | 469.015 | 187.795 | 353.151 | 2 | 712.704 | 3.219.302 |
| 94 / 2.200 / 144.154 / 4.711 dấu Việt | 1.265.126 | 599.319 | 965.719 | 2 | 1.941.504 | 8.321.444 |
| 100 / 2.000 / 150.000 / 4.200 dấu Việt | 1.263.432 | 603.533 | 946.202 | 21 | 19.902.464 | 7.805.271 |
| 300 / 10.000 / 600.000 / 40.000 emoji | 7.797.816 | 2.939.242 | 4.579.361 | 21 | 96.272.384 | 63.770.902 |
| Cùng kích thước, ký tự điều khiển phải escape | 9.855.866 | 3.953.060 | 5.623.593 | 2 | 11.264.000 | 40.515.574 |

Đây là dữ liệu giả, một nửa khối thoại, phần dư dùng làm dòng chỉ giữ nguồn. Đỉnh tracemalloc phụ thuộc môi trường, không gồm bộ nhớ native, proxy hay trình duyệt. SQLite đo các bản lặp độc lập, chưa đo JSON dự án thật, ghi đồng thời hoặc 20 lượt autosave. Ca 94 cảnh chỉ gần quy mô tệp 115 trang. V2 chưa sẵn sàng để đo đầu cuối.

**Quyết định cho P07–P12.** Giữ trần cấu trúc thử 300 cảnh, 500 khối mỗi cảnh, 10.000 khối tổng, 600.000 ký tự nguồn và bản viết, 40.000 dòng. Giữ giới hạn từng trường và 200.000 ký tự mỗi cảnh. Giữ riêng v1 và AI. Áp dụng đồng thời giới hạn byte UTF-8 thực tế theo API tối đa 8 MiB mặc định, lấy ngưỡng thấp hơn nếu cấu hình triển khai chặt hơn. Không cam kết nhận mọi tổ hợp cực đại. Bắt lỗi ký tự điều khiển bất thường, báo vượt dung lượng trước gửi và giữ bản duyệt. Không đổi trần toàn API. Dùng một JSON khi đủ nhỏ, giữ khoảng trang gọn và không gửi hình hoặc tọa độ.

**Điều kiện mở ghi.** Kiểm lại với DTO thật và reverse proxy trước khi bật, gồm phiên bản cũ, sửa dài và chọn bản xuất. Đo tải khi có nhiều snapshot. Mô phỏng 21 bản cực đại gần 96 MB cho thấy không thể giả định toàn bộ lịch sử luôn nhẹ. Nếu không đạt ngân sách, tách đọc lịch sử theo yêu cầu trước phát hành. Không cắt lịch sử hoặc làm mất v1.

### P07 · Đọc dự án dài ở backend

`feat/screenplay-long-read` → dev tại `2d789b372c18815df50ae5dcf0d0a619f51591db`, Refs #894. Dự toán 180–340 dòng. [Kiểm P07](pr-7-body.md). Chỉ nới đọc khi snapshot dàn cảnh có nguồn PDF v2 do server ghi. Chưa mở nhận v2 hoặc mở ghi dài qua API.

P07 tái hiện lỗi nền riêng khi dùng dòng toàn chữ a trong mẫu v1. Chuỗi SPACE tại backend có dấu gạch chéo ngược kép nên loại nhầm chữ và số. Bổ sung kiểm đối chiếu với trim của JavaScript ở P11 trước khi dùng chung validator. Đã tách nguyên nhân bằng mẫu dấu Việt và tái hiện đúng lỗi trần 60 thay vì thay đổi validator trong P07.

### P08 · Workspace đọc phim dài

`feat/screenplay-long-client` → dev tại `810c485589e834b2208282cc54dc2ec97f012c84`, Refs #894. Dự toán 160–310 dòng. [Kiểm P08](pr-8-body.md). Xác thực marker và tham chiếu nguồn ở từng bản, kiểm giới hạn editor và giữ công cụ AI trong phạm vi cũ.

### P09 · Sửa và xuất phim dài

`feat/screenplay-long-edit` → dev tại `b07ef7905efa987cd8899b764fc2da8008c9e86a`, Refs #894. Dự toán 210–380 dòng. [Kiểm P09](pr-9-body.md). Chỉ chấp nhận dữ liệu dài nếu bản đang lưu có nguồn v2. Kiểm thời điểm chuyển sang phiên bản khác và từ chối gửi dữ liệu dài đến AI.

SQLite local, mẫu 101 cảnh sau 20 lần tự lưu vẫn giữ v1. Tệp DB tăng từ 770048 lên 1523712 byte, phản hồi 763754 byte. Cần đo thêm với kịch bản cực đại qua proxy ở P17.

### P10 · Hợp đồng PDF v2

`feat/pdf-import-contract` → dev tại `0c5b6a1f7e38cbf844a93a7a38306facf0c5af71`, Refs #894. Dự toán 260–420 dòng. [Kiểm P10](pr-10-body.md). Giữ v1 riêng, chỉ nhận chữ, chỉ mục trang, sửa dòng đã duyệt và bản xem trước. Chưa mở tuyến ghi.

### P11 · Dựng lại bản duyệt PDF

`feat/pdf-import-validate` → dev tại `c2d8876614abef42e7da780ceacf95a021be6bb3`, Refs #894. Dự toán 300–460 dòng. [Kiểm P11](pr-11-body.md). Kiểm từng trang, khoảng dòng, sửa tay và bản xem trước trước khi tạo dự án. Sửa trim dùng chung với v1.

### P12 · Ghi PDF sau xác nhận

`feat/pdf-import-commit` → dev tại `2c95e954553734653ce37b5a96bbf2b7274c653f`, Refs #894. Dự toán 300–460 dòng. [Kiểm P12](pr-12-body.md). Hai cờ độc lập, dữ liệu trang và sửa tay lưu trong cùng giao dịch với v1, kiểm đọc khi tắt cờ và cách ly tài khoản.

### P13 · Chọn và đối chiếu PDF

`feat/pdf-import-picker` → dev tại `e74adba6a85a2e657cd487d298d598255113167e`, Refs #894. Dự toán 280–440 dòng. [Kiểm P13](pr-13-body.md). Dùng hộp Nhập kịch bản và màu hiện có, chọn PDF riêng để giữ nguyên nội dung đã dán. Dùng dữ liệu kiểm thử P01 và dự án mẫu onboarding. Hủy, thử lại, so sánh VNI trước khi duyệt.

Chrome 320/390/1440 px. PDF lỗi rồi chọn lại VNI, đối chiếu và hoàn tác, không tràn ngang hoặc POST. Bàn phím Enter, Tab, Escape và trả focus về nút mở đạt. Màu dùng lại từ globals.css, chữ/panel 15,08, trắng/accent 9,84 và focus/panel 6,47.

### P14 · Duyệt dòng và khối PDF

`feat/pdf-import-review` → dev tại `0375cc20a58012ea4c1f8e3f120c2b9464537826`, Refs #894. Dự toán 320–460 dòng. [Kiểm P14](pr-14-body.md). Đối chiếu theo trang, chỉnh dòng, vai và người nói, duyệt phần chỉ lưu nguồn, hoàn tác và dựng bản xem trước. Dùng corpus P01 và kiểu chữ hiện có.

Chrome 320/390/1440 px. Duyệt mẫu VNI, chỉnh tiêu đề và hoàn tác, không tràn ngang hoặc POST. Bàn phím Enter, Tab, Space, Escape và trả focus đạt. Kế thừa màu P13.

Kiểm bổ sung P14 trên `43f2c7a1` · Chrome 320 px đóng hộp thoại khi nhấn Escape sau sửa dòng. `tests/pdf-import.browser.cjs` phải giữ bản sửa khi từ chối bỏ, kể cả đổi bảng mã, tên phim hoặc ngôn ngữ, không chặn đóng khi hoàn tác hết, không POST và trả focus cho nút nhập.

### P15 · Điều hướng bản duyệt phim dài

`feat/pdf-import-navigation` → dev tại `9c68d43014af679c89ddfe4119ad24eb4f4767c9`, Refs #894. Dự toán 250–410 dòng. [Kiểm P15](pr-15-body.md). Nhảy theo cảnh hoặc trang, giới hạn số dòng dựng cùng lúc, đọc cảnh theo nhóm khối và quay đúng dòng. Dùng lại màu P13 và dữ liệu P01.

Chrome 159.0.8154.113, Apple M5 16 GiB, 20 lượt mỗi viewport VI/EN với 115 trang 4255 dòng tổng hợp. p95 mở/nhảy cảnh/đóng hộp sau khi đã đọc, ms, lần lượt 320 px 901/42/7, 390 px 889/42/8, 1440 px 894/41/7. Không suy ra thời gian hủy worker đang đọc, điện thoại thật hoặc máy 8 GB. Kiểm dòng cuối, quay về trang 61, Tab, Enter, Escape, IME và focus đạt. Màu chữ/soft và focus/soft dùng lại biến hiện có. Build với NEXT_PUBLIC_ENABLE_UI_LANGUAGE, NEXT_PUBLIC_SCREENPLAY_IMPORT và NEXT_PUBLIC_SCREENPLAY_PDF_IMPORT đều true. Dùng PDF_NAV_RUNS=20 node tests/pdf-navigation.browser.cjs với TOUR_TEST_URL trỏ bản local.

### P16 · Xác nhận và mở v1 PDF

`feat/pdf-import-confirm` → dev tại `9d862947d4f7e8f0c6d87e542d51a5121d8faf27`, Refs #894. Dự toán 280–440 dòng. [Kiểm P16](pr-16-body.md). Tạo dự án sau khi chốt bản duyệt, giữ ticket cùng tài khoản khi mất phản hồi, xem chữ nguồn theo trang. Dùng fixture tạm, không gửi tài liệu thật.

Chrome 320/390/1440 px bàn phím và chuột, tạo v1 từ tệp VNI và phim tổng hợp 115 trang, kiểm thoại cuối và xem nguồn theo trang. Yêu cầu dài 662006 byte. Chặn phản hồi sau 201 rồi tra cứu, đúng một POST. Thử lại TXT/Fountain và lịch sử đạt. Không đưa tên tệp vào tên phim mặc định. Màu kế thừa P13.

**Kiểm phục hồi P16** · Trên nền `9d862947`, chưa có bước xác nhận PDF. Bản thử đầu còn dùng tên tệp làm tên phim. Kiểm lại bằng `node tests/pdf-recovery.browser.cjs` trong frontend với cùng fixture SQLite tạm như `pdf-confirm.browser.cjs`, biến `FIRSTFRAME_QA_DIRECTORY` trỏ tới thư mục fixture và `PDF_CASES` tới corpus P01. Bật cả hai cờ nhập ở UI và API trong môi trường kiểm thử.

- Nhấn đúp chỉ gửi một lần. Khi chưa ghi, tra cứu trả 404 mới cho gửi lại đúng mã và nội dung đã duyệt. Nếu đã ghi nhưng mất phản hồi, tải lại và tra cứu mở đúng v1 mà không POST lần nữa. Cả hai ca chỉ tạo một dự án và giữ nguyên dự án trước.
- Tên tệp không được dùng làm tên mặc định. Mã tra cứu trong phiên không chứa kịch bản. Nguồn vẫn là chữ trước sửa. Khi bản duyệt lệch với dữ liệu nguồn và phép sửa, API trả 409, không ghi và tác giả vẫn sửa tiếp được.

### P17 · Nghiệm thu kỹ thuật PDF local

`feat/pdf-import-acceptance` → dev tại `a9429c9338c806f1583385b74866c6cfa09a44ee`, Refs #894. Dự toán 180–350 dòng. [Kiểm P17](pr-17-body.md). Đối chiếu mẫu cố định, khôi phục khi tắt cờ, backup và ghi giới hạn trước khi cân nhắc mở thử. Không phê duyệt phát hành.

Xem [nghiệm thu A1–A9 và phần chưa đạt](acceptance.md). Kiểm lại Chrome 320/390/1440, bàn phím, nhập 24 tài liệu tổng hợp đến v1, ngắt phản hồi và 62/62 ca mobile. Không thay giao diện màu. Bổ sung sửa lỗi mất liên kết người nói giữa một lượt và yêu cầu duyệt từng dòng trắng sau khi đo R1.

### P18 · Cấu hình PDF mặc định tắt trên staging

`feat/pdf-import-staging` → dev tại `492789b3a5b1a54166c9bb16120112f99458a143`, Refs #894. Dự toán 100–260 dòng. [Kiểm P18](pr-18-body.md). Kiểm đồng nhất cờ build và runtime, từ chối cấu hình lệch, giữ khả năng quay lại release cũ. Giữ issue mở vì còn nghiệm thu độc lập và staging.

Ghi nhận kiểm thử cấu hình local. 119 ca đạt, 1 bỏ qua. Chrome trên bản build tắt riêng PDF vẫn mở TXT. Khi cờ build và runtime không khớp, kiểm thử bộ cài quay lại release trước. [Quy trình bật và tắt](../../../deploy/staging/README.md). Giữ cờ PDF tắt, chưa nghiệm thu staging hoặc mời tác giả.

### P19 · Đo nền VI/EN và kịch bản trộn

`feat/pdf-import-bilingual-cases` → dev tại `9b0d8481658ec5514a9a9b8ecdf43ac6df2e2435`, Refs #894. Dự toán 330–475 dòng. [Thứ tự bảy nhóm và tiêu chí](p19-p28.md) · [Cách kiểm](pr-19-body.md). Đỏ khi chưa có sáu ca, xanh khi đo được vị trí, vai và lượt, phát hiện lỗi chủ động và giữ 24 ca cũ. Chưa sửa hành vi nhập.

### P20 + P21 · Mã lề và tiêu đề VI/EN

`fix/pdf-bilingual-headings` → dev tại `bcf7de1eb495d2588578096933e402ef098122d6`, Refs #894. Dự toán 220–360 dòng. Sau P19, trước P22. [Tiêu chí và số đo](p19-p28.md) · [Cách kiểm](pr-20-body.md). Giữ mã trong nguồn, yêu cầu duyệt khi sửa một cụm dính mã. Nếu mất chữ hoặc đổi cấu trúc theo ngôn ngữ, dừng nghiệm thu và hoàn tác PR, chạy lại các ca tọa độ và bốn tổ hợp. Giữ nguyên dữ liệu đã lưu và cờ hiện hành.

### P22 · Ranh giới cảnh theo ngữ cảnh

`fix/pdf-scene-boundaries` → dev tại `4abdf1d2631b772646149a755520cb1238920a6b`, Refs #894. Dự toán 150–320 dòng. Sau P20 + P21, trước P24. [Tiêu chí](p19-p28.md) · [Cách kiểm](pr-22-body.md). Dùng mã cùng hàng, lề và vị trí thoại để xét đầu cảnh. Dẫn tới dòng còn nghi ngờ để người viết quyết định. Nếu mất chữ hoặc sinh cảnh từ thoại, dừng nghiệm thu, hoàn tác PR và kiểm lại vị trí, người nói và nguồn. Không đổi API hay dữ liệu đã lưu.

### P24 · Đầu trang, chân trang và revision

`fix/pdf-page-margins` → dev tại `9d68fe56f0a7d8b81e5a5becda89a1f93c6b3e0b`, Refs #894. Dự toán 130–260 dòng. Sau P22, trước P23. [Tiêu chí](p19-p28.md) · [Cách kiểm](pr-24-body.md). Dùng lại vị trí và phần chữ ổn định ở mép trang, giữ nguồn từng dòng và yêu cầu duyệt. Nếu tên cuối trang hay thoại bị loại, dừng nghiệm thu, hoàn tác PR và kiểm lại các dòng gốc, tên, lượt và đầu cảnh. Giữ nguyên API và dữ liệu đã lưu.

### P23 · Người nói, chỉ dẫn và thoại qua trang

`fix/pdf-dialogue-cues` → dev tại `e9fdc33cda1699c82ba8c4c2fa92e0647f2e9f7b`, Refs #894. Dự toán 240–440 dòng, sau P24 và trước P26. [Tiêu chí](p19-p28.md) · [Cách kiểm](pr-23-body.md). Dùng cột tên, vị trí câu đáp và lượt liền trước, giữ nhãn tác giả. Cho duyệt tên và lời cùng dòng bằng hợp đồng PDF v2. Khi đổi vai đầu trang, giữ tên sửa tay, báo ngay tại lời thiếu tên và cho hoàn tác. Dùng lại màn duyệt, các mẫu VI/EN của P19 và SQLite tạm. Nếu sai người, mất nguồn hoặc bản mở lại khác bản duyệt, dừng nghiệm thu, hoàn tác PR và kiểm lại tên, lời, chỉ dẫn và trang. Không đổi dữ liệu đã lưu.

### P26 · Đọc bản tạm và duyệt nguồn

`feat/pdf-draft-preview` → dev tại `af167c688114e2441702bf61f2a6d07a7cdf2957`, Refs #894. Dự toán 260–450 dòng, sau P23 và trước P25. [Tiêu chí](p19-p28.md) · [Cách kiểm](pr-26-body.md). Dùng các mẫu P19, màn duyệt, màu và điều hướng hiện có. Khi có cảnh, cho đọc và quay lại đúng dòng dù còn cảnh báo. Nếu chưa có cảnh, chỉ tới dòng cần sửa. Tách lỗi chặn và nội dung chưa gắn vào cảnh khỏi quyết định giữ nguồn. Chỉ cho gửi khi đã duyệt đủ và xác nhận bản sẽ nhập. Nếu tự gửi, bỏ sót chữ hoặc lưu khác bản duyệt, dừng, hoàn tác PR và kiểm lại nguồn, v1 cùng dự án đang viết. Giữ hợp đồng PDF v2 và cờ hiện có.

### P25 · Chỉ dẫn và thứ tự đọc

`fix/pdf-special-directions` → dev tại `45c5ccb756657ace9fed3e5dc7e6225799705bfa`, Refs #894. Sau P26, trước P27. Dự toán 130–240 dòng. [Tiêu chí](p19-p28.md) · [Cách kiểm](pr-25-body.md). Dùng lại vai hành động và màn duyệt dòng. Kiểm MIX-2, nhãn nằm ở cột tên và câu thoại có từ trùng nhãn. Với hai cột, đọc bản tạm, đối chiếu thứ tự từng dòng với trang gốc rồi mới cho lưu. Nếu không giữ được thứ tự, dùng bản một cột. Dừng và hoàn tác PR nếu tạo thoại giả, đổi thứ tự hoặc gửi khi chưa xác nhận. Kiểm lại nguồn, bản lưu đầu tiên và dự án đang viết.

### P27 · Nghiệm thu PDF đầu cuối

`fix/pdf-import-acceptance` → dev tại `0029bc3e532f3104497fc58daa9cb39666d2f747`, Refs #894. Sau [P25](https://github.com/thomasMinh1995/firstframe-ai/pull/921), trước quyết định G1. Dự toán 320–475 dòng. [Tiêu chí PDF1–PDF6](p19-p28.md) · [Cách kiểm](pr-27-body.md). Chốt nhãn mẫu trước khi chạy. Kiểm trang ảnh, chữ ẩn, xoay, hạn mức và đường lưu, sửa, mở lại, xuất từng phiên bản với mẫu VI, EN và trộn. Dùng bộ đọc, bộ đo và giao diện sẵn có. Chỉ sửa lỗi tái hiện được. Không thêm OCR, AI hoặc hợp đồng mới. Tách hồi quy A–E khỏi phim độc lập. Dừng nếu thiếu chữ, sai người không báo, gửi sớm, ghi trùng hoặc mất phiên bản. Giữ nguồn và v1, kiểm tra yêu cầu đang chờ, thử phục hồi trên bản sao rồi kiểm TXT/Fountain. Không thay đổi cờ dùng chung trong lượt đo.

### P29 · Thoại qua trang khi đổi khổ

`fix/pdf-continuation-page-width` → dev tại `cb77229ff624d411cc32b0316650a6020bf9ba59`, Refs #894. Sau [P27](p27.md) và quyết định P28. Dự toán 120–270 dòng. [Cách kiểm](pr-29-body.md). Kiểm hai cặp VI/EN, cùng chữ và lề, chỉ đổi trang 2 từ dọc sang ngang. Giữ đúng 9 dòng nguồn, hai cảnh và hai lượt có phần lời ở dòng 3, 6 và dòng 9. Chỉ dẫn và tên lặp ở dòng 4–5 cần duyệt riêng. Hai phần lời cùng lượt có thể ở hai khối PDF v2. Trên 10 biến thể, kiểm cả trường hợp thay đổi lề. Nếu chưa rõ, đánh dấu các dòng liên quan, chặn xác nhận tới khi duyệt. Dừng và hoàn tác thay đổi nếu sai vai không báo, mất chữ hoặc ghi sớm. Kiểm lại nguồn và bản đầu trên SQLite. P30 xử lý chiều chữ riêng. Chỉ giảm cảnh báo ở P31 sau khi kiểm cả hai lỗi.

[PR #926](https://github.com/thomasMinh1995/firstframe-ai/pull/926) đã vào `dev` tại `e13d91c3`. [Staging](https://github.com/thomasMinh1995/firstframe-ai/actions/runs/52894399446) triển khai thành công, HTTPS trả 200. Đoạn mã nhập và PDF worker khớp bản chạy thử tại máy. Trên Chrome tại máy, cả 4 mẫu VI/EN dọc và ngang giữ đúng người nói, duyệt riêng dòng 4 vẫn chặn lưu. Còn kiểm bốn tệp trong phiên đăng nhập staging, dừng trước khi tạo dự án.

### P30 · Báo chữ xoay khi đối chiếu PDF

`fix/pdf-rotated-page-preview` → `dev` tại `877663b7fee2ecc3439fffa426c013751f276ec7`, Refs #894. Tái hiện trên `e13d91c3` trước khi cập nhật từ #927. Dự toán 80–170 dòng, gồm kiểm thử và tài liệu. [Cách kiểm](pr-30-body.md).

- Dùng nhãn và thao tác của `PdfPicker`, `ImportDialog` và mẫu VI/EN hiện có. Giữ nguyên bước chọn, đang đọc, dừng và báo lỗi lớp chữ. Dựa vào hướng dòng sau khi PDF.js tính chiều hiển thị. Báo ngay trang đầu có chữ xoay, đánh dấu đủ các trang trong danh sách và khóa phân tích. Cho đối chiếu, chọn lại tệp hoặc hủy bằng bàn phím. Giữ bản đã dán khi quay lại và hỏi trước khi bỏ. Tệp mới cần đồng ý lại.
- Trên `EN-2`, `VI-2-together` và hai trang đầu của `MIX`, chỉ xoay trang 2. Chặn đúng 9/9 bản 90°, 180°, 270° và cho qua 3 bản 0° cùng 3 bản EN có bù góc. So chữ, thứ tự, cảnh và người nói. Kiểm thêm hai trang cùng xoay, bản ngang P29, chữ nghiêng, khoảng trắng và số trang xoay, hai quyết định riêng của `MIX-2`. Dùng giao diện VI/EN ở 320, 390 và 1440 px.
- Dừng và hoàn tác PR nếu chặn nhầm đối chứng, cho qua chữ đảo, làm mất bản nháp hoặc ghi sớm. Giữ nguyên hợp đồng PDF v2, cờ hiện có và điều kiện G1. Sau khi tích hợp, kiểm lại trên staging trước khi tạo dự án. Đo cảnh báo dư riêng ở P31.

[PR #928](https://github.com/thomasMinh1995/firstframe-ai/pull/928) đã vào `dev` tại `f67ebf25`. [Staging](https://github.com/thomasMinh1995/firstframe-ai/actions/runs/52901226641) triển khai thành công, HTTPS trả 200. Mở được hộp chọn PDF trong phiên đăng nhập. Tiện ích Chrome chặn chọn tệp. Mã nhập PDF và worker trên staging khớp từng byte với bản thử tại máy. Trên Chrome tại máy, 27 tệp × 6 cấu hình đều đúng, mỗi cấu hình chặn 12 tệp lỗi và cho qua 15 đối chứng. Bốn tệp đổi khổ P29 vẫn đúng. Còn kiểm các tệp trực tiếp trên staging, dừng trước khi tạo dự án.

### P31 · Giảm cảnh báo dư khi đọc thoại

`fix/pdf-dialogue-review-flags` → `dev` tại `07c3cb24af6c42dcaadbf79a900f9a82fc5192cc`, Refs #894. Đo trước sửa trên `f67ebf25`. #929 chỉ sửa Critic ở backend và tài liệu kèm theo, giữ nguyên frontend. Dự toán 100–200 dòng gồm kiểm thử và tài liệu. [Cách kiểm](pr-31-body.md).

1. Chốt đáp án trên P01, P19 và hai cặp VI/EN cùng chữ, khác chỗ ngắt trang. Đối chiếu riêng 66 lượt A–E có tên và lời đầu khác trang với bản gốc tại máy. Chỉ ghi số tổng hợp.
2. Kiểm vùng VNI rõ dùng chung phông với Unicode. Giữ lựa chọn từng vùng và hoàn tác. Đo lại trước khi xét tên cuối trang có lời đầu ngay trang kế. Giữ cảnh báo khi câu đã bắt đầu, cột hoặc khổ trang thay đổi, có chỉ dẫn xen giữa, lời giống đầu cảnh hay còn lỗi khác.
3. Chỉ giữ từng sửa đổi khi cùng đầu vào giảm số lượt cần xem trước mọi thao tác, tất cả vị trí bỏ cờ khớp đáp án, không đổi chữ, vai hay khoảng thoại. Giữ 30 chỗ chặn A–E và kiểm lại P29, P30, bộ 26 PDF, hai phiên bản trên SQLite riêng. Nếu sai vai không báo, mất chữ, ghi sớm hoặc trùng, dừng và hoàn tác sửa đổi gây lỗi rồi kiểm lại nguồn và cả hai phiên bản. G1 vẫn mở.

#### Kết quả tại máy so với `f67ebf25`

- **Bảng mã** · Trong vùng một từ in hoa, dùng độ rộng chữ của hai cụm bên cạnh cùng phông để kiểm xem cặp VNI có chiếm một ô chữ. Tám vùng P01 hỗn hợp khớp bản in. Số lượt có cờ giảm từ 16 xuống 12 trên 48. Cả ba nhóm Unicode, VNI và hỗn hợp đều còn 4/16 do ngắt giữa câu. Đúng 134/134 phép đổi và 48/48 lượt chuẩn. Bước này không giảm cờ trên A–E hoặc P19.
- **Tên cuối trang** · Chỉ xét 15% cuối và đầu hai trang liền kề cùng khổ. Trên P19, đúng 7/7 lượt, số lượt có cờ giảm từ 3 xuống 1. VI-2 từ 2 lượt, 4 dòng xuống 1 lượt, 2 dòng. Lời gọi “Ngoại.” vẫn cần duyệt. EN-1 từ 1 lượt, 6 dòng xuống 0 lượt, 4 dòng. Hai đối chứng cùng trang giữ nguyên, lần lượt 1 lượt, 2 dòng và 0 lượt, 4 dòng. MIX-2 vẫn cần hai quyết định thứ tự.
- **A–E** · So với hình trang gốc tại máy, 52/52 lượt bỏ cờ khớp chữ, tên và khoảng lời. Trong 66 lượt có lời đầu khác trang với tên, giữ 13 lượt có chỉ dẫn xen giữa và một lượt còn nghi vấn bảng mã. Giữ cả 46 lượt đã bắt đầu nói ở trang trước. Không đổi 25.143 dòng nguồn, 708 mốc cảnh, tên và khoảng lời của 4.169 lượt đề xuất trên 554 trang.

| Phim | Lượt có cờ trước → sau | Dòng P19 → P30 → P31 trước thao tác | Chặn | Lựa chọn nhóm | Dòng còn lại sau chọn P30 → P31 | Mở / chọn nhóm tự động P31 (ms) |
|---|---:|---:|---:|---:|---:|---:|
| A | 78 → 56 | 951 → 1.007 → 963 | 1 | 2 | 345 → 301 | 1.225 / 35 |
| B | 98 → 88 | 895 → 606 → 586 | 4 | 1 | 339 → 319 | 1.935 / 14 |
| C | 64 → 56 | 948 → 676 → 660 | 4 | 1 | 356 → 340 | 1.073 / 20 |
| D | 47 → 47 | 414 → 452 → 452 | 20 | 2 | 245 → 245 | 905 / 29 |
| E | 62 → 50 | 867 → 491 → 467 | 1 | 2 | 312 → 288 | 920 / 28 |
| Tổng | 349 → 297 | 4.075 → 3.232 → 3.128 | 30 | 8 | 1.597 → 1.493 | |

Chrome 159, một lượt mỗi phim ngoại tuyến, kiểm cả hoàn tác, không lưu. Chưa đo thời gian đọc hay số quyết định thực tế của tác giả. So với P19, tổng số dòng trước thao tác giảm 23,2%. Chưa phim nào đạt mục tiêu giảm 80%, A và D vẫn cao hơn P19. Đây là hồi quy trên các bản đã biết. [G1](p19-p28.md) vẫn cần phim dài VI và EN giữ riêng có hai người chấm độc lập, thiết bị thật và kiểm tra toàn trình trên staging.

## Theo dõi sau P40

[Biên bản A–E](acceptance.md#g1-p40-ae) ghi ba mốc trên `3c1f4759`. [#1020](https://github.com/thomasMinh1995/firstframe-ai/pull/1020) đã qua kiểm D trên staging `d22f10d3`. [P42](pr-42-body.md) thử giảm thao tác duyệt từng dòng theo [phiếu P41–P43](checklist.md#g1-p41-p43). [P43](pr-43-body.md) giới hạn ở ba cờ chuyển cảnh đã đối chiếu sau khi kiểm P42 trên staging. Giữ nguyên điều kiện G1.

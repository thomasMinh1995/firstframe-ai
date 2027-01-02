# Checklist nghiệm thu nhập PDF phim điện ảnh

Theo [kế hoạch triển khai](plan.md). Đối chiếu [bằng chứng local](acceptance.md). Ô còn trống có thể đã kiểm một phần. Ghi SHA, cấu hình, phiên bản bộ đọc, bảng mã, trình duyệt, máy, hạn mức và mã ca ẩn danh trước mỗi lần đo. F1 cảnh đã chốt. Chốt các ngưỡng còn lại trước khi mở tập đánh giá.

**[Đợt kiểm 31/12/2026](../feature-film-screenwriting/g0-g1-96d16c6f.md#g1)** · Ở #948, P32 giữ đủ 12 quyết định trên từng giao diện. Mỗi mẫu P34 giữ 25 dòng, 9 quyết định và 3 cảnh. MIX-2 staging mới đến bước xem cuối. PDF3 chưa đủ bằng chứng. PDF5 chưa có p95 sau ba lần gián đoạn. PDF6 còn thiếu 413 khi đăng nhập staging. Các mục cần kiểm trên cùng SHA vẫn để mở.

## A. Chuẩn bị và đo độc lập

- [ ] QA dùng PDF tổng hợp tự tạo, có dữ liệu chuẩn theo trang, vùng, văn bản, cảnh, vai, người nói, thứ tự và liên kết qua trang. Không dùng đoạn phim thật làm fixture repo.
- [x] Tạo tối thiểu 24 ca nhỏ, chia đều Unicode, VNI và hỗn hợp. Có cặp cùng nội dung khác font và cặp có/không dòng trắng. Thêm phim dài tổng hợp và tệp 115 trang chỉ ở máy.
- [ ] Hai người được phép đọc đánh dấu độc lập tệp tham chiếu theo trang hiển thị, phân xử bất đồng trước khi so kết quả. Nếu chưa đủ quyền hoặc nhân lực, báo phần chưa kiểm. Tách tài liệu dùng tinh chỉnh và tài liệu giữ riêng theo phim, không chia các trang cùng phim sang hai tập.
- [ ] Đo ba lần trên cùng nguồn gồm văn bản phẳng, giải mã có giữ bố cục và kết quả sau tác giả duyệt. Tách chỉ số tự động khỏi số sau sửa. Không dùng bản TXT đã chèn dòng làm đầu vào chính.
- [ ] Đối chiếu bộ đo bằng lỗi chủ động mất trang cuối, nhân đôi câu, đổi người nói, ghép hai lượt, tách một lượt, lệch dấu và sai thứ tự.

## B. Ngưỡng đề xuất trước khi cho thử có giám sát

| Chỉ số | Cách chấm | Điều kiện |
|---|---|---|
| Độ đúng chữ | Khoảng cách chỉnh sửa ký tự chia số ký tự chuẩn sau NFC, thống nhất xuống dòng và khoảng trắng trình bày, giữ dấu, chữ hoa và dấu câu | Đúng toàn bộ bảng chuyển tổng hợp. Tỷ lệ lỗi ≤ 0,5% trên mỗi phim thật hỗ trợ, báo riêng vùng VNI và Unicode. |
| Ranh giới cảnh | Ghép một–một theo vị trí tiêu đề chuẩn trên trang. Tính precision, recall và F1 | Đã chốt F1 ≥ 98% mỗi phim. Ghi riêng precision và recall, không thêm ngưỡng chặn |
| Lượt thoại | Ghép một–một theo khoảng nguồn đầu và cuối đã gắn nhãn, bỏ ngắt dòng trình bày. Tách/gộp sai tính lỗi. | F1 ≥ 95% mỗi phim |
| Gán người nói | Số lượt đúng cả ranh giới và người nói chia tổng lượt chuẩn. Thiếu hoặc bỏ qua vẫn tính sai. Đo thêm số gán sai trong các lượt không cảnh báo. | ≥ 95% trước sửa, 0 gán sai không cảnh báo trong tập nghiệm thu |
| Công duyệt · PDF3 | Trước thao tác, đếm mỗi lượt thoại chuẩn cần xem một lần dù có nhiều cờ, kể cả cờ bắt buộc. Chia cho tổng lượt thoại chuẩn của cùng phim. Ghi riêng lỗi chặn, vùng mơ hồ, số quyết định tay, thời gian duyệt và lỗi sửa ngoài cảnh báo. | ≤ 10% trên từng phim dài độc lập, ít nhất một phim VI và một EN. Không gộp phim hoặc lấy số sau duyệt nhóm. Mẫu ngắn, phim tổng hợp và A–E chỉ dùng hồi quy. Thiếu phim hoặc nhãn đã phân xử thì chưa đủ bằng chứng. |
| Toàn vẹn | Đối chiếu trang, thứ tự, dòng chỉ giữ nguồn, cảnh, tên và thoại sau duyệt với bản chuẩn đã chốt | 100% trang được kiểm kê, 0 mất/lặp ngoài quyết định và 0 sai người nói sau duyệt |
| Lưu và riêng tư | Kiểm network, DB, API, bản mở lại và xuất | 0 nội dung rời máy trước xác nhận, 0 gọi AI, một dự án mới, v1 và nguồn không đổi |

Precision = số ghép đúng / số dự đoán. Recall = số ghép đúng / số chuẩn. F1 là trung bình điều hòa của hai tỷ lệ. Không có mẫu thì ghi N/A và kiểm riêng cảnh không thoại có phát sinh thoại giả hay không. Báo số đếm và mẫu số từng phim, từng loại font, kèm tổng. Không coi việc vượt ngưỡng trên một phim là bằng chứng khái quát.

## C. Ma trận kiểm

- [ ] **Đọc tệp** · Tệp sai đuôi, hỏng, khóa, PDF ảnh, trang trắng, trang trộn ảnh và chữ, chữ ẩn, xoay, nhiều cột, quá lớn, hủy giữa chừng, đổi tệp và đăng xuất. Không treo, không chạy nội dung tệp, không tự bỏ trang.
- [ ] **VNI** · Phông subset, thiếu tên, ánh xạ sai, dấu qua hai cụm, tiếng Việt xen tiếng Anh, ký tự lạ, chữ Unicode cùng trang. So sánh vùng gốc, đổi cách đọc, đổi lại, kiểm không chuyển hai lần.
- [ ] **Cấu trúc** · Bìa, số trang, mã cảnh lặp hai lề, hành động toàn chữ hoa, cảnh không thoại, hai tên liên tiếp, tên nhiều từ, V.O./O.S., ngoặc diễn xuất, song thoại, MORE/CONT'D, thoại qua trang và trang sau mở cảnh mới.
- [ ] **Hồi quy thực tế** · Chọn trực tiếp PDF 115 trang. Hai cảnh đầu phải nhận đúng lượt thoại đã kiểm thủ công dù thiếu dòng trắng. Đối chiếu từng trang với bản chuẩn. Không cố định 93 hay 94 là số cảnh đúng.
- [ ] **Duyệt** · Thu phóng và nhảy tới trang, đổi vai, tách/gộp, sửa mã, hoàn tác, thay nguồn, hủy và tiếp tục dự án trước. Kiểm Escape, focus, IME, VI/EN, màn 320/390 px và desktop.
- [ ] **Hạn mức** · Thử dưới, bằng, vượt mỗi trần, đặc biệt 59/60/61 cảnh và 999/1.000/1.001 khối. Thử chuỗi nhiều byte, JSON sát trần, body gửi từng phần, timeout và 413 qua proxy. Cùng cách đếm code point ở JS/Python.
- [ ] **Lưu thật** · Chạy SQLite tạm. Chặn payload thay đổi sau duyệt, thiếu dòng, sai ID, phiên bản lạ, chưa xác nhận và truy cập chéo. Giả lập lỗi giữa transaction, mất phản hồi, nhấn đôi, request_id cũ khác nội dung, tranh chấp hai tab.
- [ ] **Biên tập** · Mở và sửa cảnh đầu, giữa, 61, cuối. Lưu, tải lại, tìm v1, so nguồn, kiểm dàn cảnh, sửa tiếp v2. Xuất riêng v1 và v2, kiểm tiếng Việt và câu cuối. Kiểm số trang xuất có thể thay đổi theo dàn trang.
- [ ] **Hiệu năng** · Đề xuất máy chuẩn 8 GB RAM, ghi CPU và trình duyệt. Chạy 20 lần trên fixture tương đương 115 trang. Đo p95 từ chọn đến có thể duyệt ≤ 15 giây, nhảy cảnh ≤ 250 ms, phản hồi hủy ≤ 1 giây. Đo đỉnh bộ nhớ, kích thước phản hồi, số lần ghi và tăng DB qua 20 lần sửa. Kiểm riêng mobile và phim sát trần, ghi rõ thiết bị nào chưa đạt.
- [ ] **Khôi phục** · Tắt cờ sau khi tạo phim dài, tra kết quả ghi, đọc nguồn, sửa, xuất, kiểm dự án cũ, TXT/Fountain và A1–A9. Không mở staging nếu chưa chứng minh đường quay lại.

## D. Lệnh và bằng chứng khi triển khai

Dùng worktree sạch, không nạp hoặc liên kết bất kỳ .env nào của repo. Truyền cấu hình local rõ ràng, kiểm đích SQLite mới trong thư mục tạm và vô hiệu tự nạp dotenv. Chạy test mới riêng trước và sau thay đổi, ghi nguyên nhân đỏ và bằng chứng xanh. Các lệnh hiện có từ thư mục tương ứng, bổ sung test PDF cụ thể vào từng PR khi tạo.

```sh
# frontend/
pnpm typecheck && pnpm lint && pnpm test && pnpm build && git diff --check
# Sau khi dựng fixture QA cách ly, server và trình duyệt theo hướng dẫn repo
node tests/screenplay-import.browser.cjs
pnpm test:browser:screenplay-mobile
# backend/
PYTHON_DOTENV_DISABLED=1 python -m pytest tests/test_screenplay_import*.py
# Từ thư mục gốc
git diff --check origin/dev...HEAD
git diff --numstat origin/dev...HEAD
```

- [ ] Bổ sung suite dự án, dàn cảnh, biên tập, phân quyền, phiên bản, xuất và request body theo diff. Kiểm số dòng PR trên GitHub, issue, review và CI trên head cuối.
- [ ] Staging khi được phép dùng fixture tổng hợp trước, kiểm build, API, cờ, lưu và tắt cờ. Không dùng kịch bản riêng tư làm dữ liệu smoke.
- [ ] Sau khi đạt kỹ thuật, mời 5 tác giả theo phạm vi đồng ý riêng. Mỗi người dùng một phim có quyền thử. Ghi độc lập thời gian đọc, duyệt, sửa, trợ giúp, lỗi gán vai, tìm lại v1 và xuất. Mục tiêu thăm dò ≥ 4/5 tự hoàn tất. Không loại người bị chặn khỏi mẫu. Nếu so tốc độ với chép tay, dùng hai đoạn tương đương và đảo thứ tự theo [kế hoạch gốc](../import-screenplay/plan.md), không so toàn phim với một đoạn.
- [ ] Báo kết quả, ca thất bại, điều kiện dừng, quyết định giữ tắt hoặc đề xuất mở rộng. Không tự triển khai production.

### Quyết định G1 và theo dõi công duyệt

- [ ] **G1 · An toàn P32 trước tạo mới** · Theo [kiểm P32 trên staging](https://github.com/thomasMinh1995/firstframe-ai/blob/a94b698f758dfa412cf3bb02e71d2a3e82254f5a/docs/plans/import-screenplay-pdf/p32-p34.md#L76), trên `cdb03310`, mẫu ba trang có 12 dòng chỉ lưu nguồn. Trả nhóm, trả một mã và sửa mã lần lượt cho 6, 1 và 3 dòng cần kiểm. Đã hoàn tác và hủy trước tạo mới. Kiểm lại trên bản nghiệm thu. Mẫu tổng hợp ba trang ở cả hai giao diện VI/EN có 12 dòng trong **Chỉ lưu nguồn**, 0 dòng dàn trang cần duyệt. Không tự xác nhận. Trả nhóm số trang về duyệt phải thấy 6 dòng, chưa chọn sẵn, hoàn tác về 0. Trả một mã cảnh phải thấy 1 dòng. Chọn chỉ giữ ở nguồn rồi sửa mã thành `99` phải thấy 3 dòng. Hoàn tác rồi sửa tiêu đề để kiểm cả hai mã được đưa về duyệt. Mọi sửa đổi hủy xác nhận cuối. Giữ cảnh báo, chặn ghi sớm.
- [ ] **G1 · P32 sau xác nhận** · Trên mẫu gốc, sau xác nhận chỉ tạo một dự án, giữ đủ 12 quyết định `keep_source_only` và vị trí nguồn. Lưu, mở lại, sửa và xuất v1/v2 đúng chữ, vai, người nói và thứ tự. Không đưa số trang hay mã lề vào lời thoại.
- [ ] **P33 · Đọc bảng mã** · P33 · [#934](https://github.com/thomasMinh1995/firstframe-ai/pull/934) đã vào `bdcc1421`. [P33 · hai mẫu trên staging](https://github.com/thomasMinh1995/firstframe-ai/blob/a28ed08c4f4a4ab9110e8fcb08dfc9e52bd24241/docs/plans/import-screenplay-pdf/p32-p34.md#L109-L113) tại `430fb4b7` chỉ đến bản xem cuối. Kiểm Unicode giữ chữ và 0 cờ, VNI còn 3 cờ trước khi chọn và 0 sau chọn. Thử đổi cách đọc, hoàn tác và xác nhận lại.
- [ ] **P34 · Trước tạo mới** · Dùng mẫu VI, EN và trộn. Kiểm chỉ dẫn nhiều dòng, tên ghép, nhãn OMITTED, cặp MORE/CONT’D, tên lặp và đầu trang. Trả dòng về duyệt, sửa tên hoặc lời để kiểm lại cả cặp dấu nối, hoàn tác và kiểm ca thiếu dấu hoặc đổi khổ. Giữ cảnh báo và chặn khi thiếu căn cứ.
- [ ] **P34 · Sau xác nhận** · Sau xác nhận, mỗi mẫu P34 ba trang giữ 25 dòng nguồn, 9 quyết định chỉ lưu nguồn và 3 cảnh. Mẫu P32 riêng giữ 12 quyết định. Mở lại và xuất đúng cả hai bản, thử lại sau mất phản hồi chỉ tạo một dự án.
<a id="g1-regression"></a>

- [ ] **P35 · Trước tạo** · MIX-2 hết hai chặn thứ tự vẫn phải duyệt hai vai. Trên D, xác nhận thứ tự ở 20 vị trí giữ 77 dòng cần xem, dòng 313 còn cờ. Chưa mở bản cuối. Hoàn tác khôi phục 20 chặn.
- [ ] **P36 · Trước tạo** · E có 74 dòng cần xem và 1 chặn. Giữ đủ 15 nhãn có chú thích cần duyệt, 22 dòng lời, 7 chỗ nối. Kiểm dòng 937–942 và đoạn qua trang 85–86. Mẫu song ngữ đi từ 2 → 1 → 0, đúng ba người nói.
- [ ] **P37 · Trước tạo** · Kiểm 1/3/4/1 dòng đầu A/B/C/E. Chỉ chuyển dòng tác giả chọn. Với cụm OMITTED trống ở B, 144 → 143 cảnh, hoàn tác về 144. Cảnh gốc 82/89/114/116 giữ 9/14/14/5 khối. Kiểm [mốc 30 → 20 chặn](p35-p37.md#g1-p37) theo đúng lựa chọn, không bỏ cảnh báo khác. Hủy trước khi tạo từ A–E.
<a id="g1-p38"></a>

**P38 · Bắt buộc trước tạo mới** · [#977 và đáp án từng trang](p38-p40.md). Ghi SHA frontend và backend, hai image, phiên đăng nhập, trình duyệt, ngôn ngữ và kích thước màn hình.

- [ ] Trên D, kiểm 3/3 cụm ở trang 8, 30, 114. Có 5 + 8 + 8 = 21 dòng hiển thị, trong đó 4 + 8 + 8 = 20 dòng bị chặn. Chọn cả dòng nối 313. Đổi cột chỉ đổi tiêu điểm. Đối chiếu với nguồn và bản tạm, không tự đổi vai hoặc thứ tự nhập.
- [ ] Kiểm 320, 390 và 1.440 px, tiếng Việt và Anh, bàn phím và tiêu điểm. Mẫu hai cột hành động giữ vai. Khi không rõ cột, giữ cảnh báo và duyệt từng dòng. Nếu sai người nói, dừng và yêu cầu nguồn một cột.
- [ ] Trong ca kiểm cơ chế riêng, D có 77 dòng cần duyệt và 20 chặn. Mỗi xác nhận thứ tự chỉ gỡ một chặn. Sau 20 lần, còn 77 dòng cần duyệt, 0 chặn và bản cuối vẫn khóa. Hoàn tác đủ 20 lần phải khôi phục 20 chặn. Thử sửa dòng đã xác nhận và kiểm lại thứ tự. Hủy trước khi tạo dự án.
- [ ] Ghi số cụm khớp, dòng thiếu hoặc lặp, chặn, vai sai, hoàn tác và trạng thái bản cuối. Mỗi sai lệch giữ G1 mở. P39 và P40 không phải điều kiện chờ. Nếu được tích hợp vào bản chọn thì kiểm riêng hành vi đã thay đổi.

<a id="g1-p39-p40-check"></a>

**P39–P40 · Hồi quy khi bản chọn có #996 và #1006** · Ghi SHA, mã bằng chứng và kết quả từng phim theo [bảng đối chiếu](p38-p40.md#g1-p39-p40). Giữ nguyên ngưỡng PDF1–PDF6.

- [ ] **Trước tạo** · Đối chiếu A–E trên staging. Từ 489/30, thử 9 dòng mở đầu và B1924 riêng, còn 479/20. B có 144 → 143 cảnh khi xử lý cảnh trống. Kiểm hoàn tác về 144 rồi chọn lại. D giữ 77 dòng cần duyệt, 20 chặn trước kiểm P38.
- [ ] **Duyệt cặp** · Kiểm B1686–1688, B3170–3172, C3751–3753 và C3937–3939. Mỗi lần chỉ duyệt hai đầu, giữ dòng nối. Đối chiếu với duyệt riêng, từ 479/20 còn 471/20. Hoàn tác một lần phục hồi cả cặp. Sửa sau duyệt phải mở lại cờ liên quan. Loại 17 ứng viên còn lại khỏi duyệt chung. Giữ bản cuối bị khóa khi còn chặn. Hủy trước khi tạo.
- [ ] **Toàn trình** · Trên cùng SHA, dùng mẫu tổng hợp được phép. Đối chiếu lựa chọn giữ ở nguồn với gắn vào cảnh 1, duyệt cặp với duyệt riêng. So nguồn, vai, nội dung, thứ tự, bản tạm, bản lưu, lần mở lại và PDF v1/v2. Kiểm gửi lại cùng mã chỉ có một dự án. Đổi SHA thì kiểm lại hai lượt.

- [ ] **P35–P38 · Toàn trình** · Khi được phép, dùng mẫu tổng hợp cho từng trường hợp trên cùng SHA. Với P38, duyệt riêng vai và thứ tự, so bản tạm với bản đã lưu. Thử gửi lại sau mất phản hồi chỉ tạo một dự án. Kiểm thứ tự, vai, tên, chỗ nối và nguồn của từng dòng. Tiêu đề sao chép nguyên văn giữ nguồn nhập. Tiêu đề viết mới ghi nhận tác giả. Mở lại, sửa và so hai PDF v1/v2 với bản đã chọn. Đổi SHA thì kiểm lại cả hai lượt.
- [ ] **Quyết định G1** · G1 chỉ đạt kỹ thuật khi đủ PDF1–PDF6 và qua hai lượt trên cùng SHA staging có #932, #934, #939, #948, #950, #956 và #977. Trong phiên đăng nhập, kiểm lại P29–P31, an toàn P32, hồi quy P33–P34 và P35–P38 rồi dừng trước khi tạo dự án. Khi được phép, kiểm toàn trình từ chọn tệp đến xác nhận, lưu, mở lại và xuất v1/v2. Ghi riêng lượt kiểm trước tạo mới (4 mẫu đổi khổ, 9 bản xoay, 6 đối chứng và 2 cặp ngắt trang VI/EN) và lượt tạo → sửa → mở lại → xuất v1/v2 khi được phép.
- [ ] **P32–P34 · Công duyệt** · Với từng phim A–E, ghi số dòng cần duyệt trước thao tác so với P19 và bước liền trước. Đối chiếu [kết quả P33 · a94b698f](https://github.com/thomasMinh1995/firstframe-ai/blob/a94b698f758dfa412cf3bb02e71d2a3e82254f5a/docs/plans/import-screenplay-pdf/p32-p34.md#L92-L107) với [phiếu đo P33](https://github.com/thomasMinh1995/firstframe-ai/blob/a94b698f758dfa412cf3bb02e71d2a3e82254f5a/docs/plans/import-screenplay-pdf/checklist.md#L66-L67) trên cùng SHA. P32 ([#932](https://github.com/thomasMinh1995/firstframe-ai/pull/932)) đã vào [dev cdb03310](https://github.com/thomasMinh1995/firstframe-ai/commit/cdb033107b21cbccf2e0ec253fc9964b39dc8d5d). Tại máy còn 1.493 dòng trước thao tác. P33 tại máy còn 790 dòng, giảm 80,6% so với P19. Đạt 3/5 phim. Đã đối chiếu 703 dòng hết cờ và giữ 30 vị trí chặn. Sau P33, D và E còn thiếu 163 và 9 dòng. P34 tại máy còn 511 dòng, giảm 87,5% so với P19. Đạt 5/5 phim. Đây là kết quả hồi quy. Mục tiêu giảm ≥ 80% từng phim được xét riêng với PDF3 và G1.

<a id="g1-p41-p43"></a>

### Theo dõi P41–P43 sau #1019

[#1020](https://github.com/thomasMinh1995/firstframe-ai/pull/1020) đã vào [staging `d22f10d3`](p41-p43.md#staging-p41). Giữ [P38](#g1-p38), [P39–P40](#g1-p39-p40-check), hai lượt cùng SHA và PDF1–PDF6. Đổi SHA thì kiểm lại cả hai lượt.

- [x] **P41 · P0** · Đã kiểm D trên staging ở cả hai giao diện rồi hủy. So nguồn, vai, thứ tự và người nói trong bản tạm ở trang 8, 30, 114. Đủ 3 cụm, 21 dòng, 20 chặn. D313 không bị chặn. Nếu thứ tự sai hoặc dễ nhầm xác nhận vị trí với duyệt vai, dừng trước P42.
- [x] **P41 · Thử riêng** · Sau 20 xác nhận vị trí, số chặn 20 → 16 → 8 → 0, vẫn cần duyệt 77 dòng và bản cuối vẫn khóa. Hoàn tác 20 lần khôi phục đủ 20 chặn. Ở lượt riêng, sửa D309 sau xác nhận phải kiểm lại vị trí. Không gộp lượt này vào [A–E](acceptance.md#g1-p40-ae).
- [ ] **P42 · P1 · Đã kiểm B/C/D trên staging, chờ đo với tác giả** · Đạt 9 → 5 thao tác trên 5 dòng thường VI và EN. Chỉ thử khi dòng được duyệt riêng và có đích tiếp. Loại trừ cặp P40, dòng chặn, nhiều cột, chỉ giữ nguồn, nhóm, mở đầu và cảnh trống. Dừng đúng lỗi chặn, hoàn tác đạt. Chưa đo thời gian với tác giả. Không tự lưu.
- [x] **P43 · P2 · Hồi quy trước tạo** · [A/B trên 2fdba16d, C/D/E trên 36ee4bdb](p44-p46.md#mốc-p43). Đúng ba chuyển cảnh C342, C1479, C4203. Cần kiểm lại trên cùng SHA khi nghiệm thu G1.

<a id="g1-p44-p46"></a>

### Theo dõi P44–P46

- [x] **P44 · P0 · [Dừng ở khảo sát](p44-p46.md#p44-result)** · Kiểm 3/3 cụm D, 21 dòng, 20 chặn. Giữ P41. Vẫn thiếu biểu diễn thoại đồng thời.
- [x] **P45 · P1 · [Dừng ở khảo sát](p44-p46.md#p45-result)** · 0/9 cặp an toàn. Bốn cặp qua bộ lọc thử đều lẫn chỉ dẫn, mô phỏng vẫn cần 8 thao tác. Giữ 4/4 cặp qua trang và P42. Đã kiểm hoàn tác trên mẫu tổng hợp.
- [ ] **P46 · P2 · Kỹ thuật** · [Ba mốc](p44-p46.md#mốc-p43), ghi riêng P44/P45, bảo toàn chữ và người nói. Đo thời gian có người thử, ghi rõ phần chưa đo.
- [ ] **P46 · G1** · Giữ PDF1–PDF6 và hai lượt trên cùng SHA. Cần phim dài VI/EN độc lập, hai người chấm có phân xử, kiểm hiệu năng và khôi phục.

### Phiếu đo cho mỗi lần chạy

| Mã ca và môi trường | Trang đọc/chuẩn | Lỗi chữ VNI/Unicode | Cảnh và thoại đúng/dự đoán/chuẩn | Đúng người/tổng, sai không báo | Mục duyệt và phút sửa | Lưu, mở lại, v1, xuất | Kết luận |
|---|---|---|---|---|---|---|---|
| [P38 · D](p38-p40.md) tại máy | 3/3 cụm | 21 vị trí đúng hai nhóm | Vai và thứ tự trước thao tác giữ nguyên | Chưa chấm độc lập | 77 cần duyệt, 20 → 0 → 20 chặn khi thử và hoàn tác. Chưa đo phút | Không tạo dự án | Chờ kiểm trực tiếp staging |
| [P37 · A–E](p35-p37.md#g1-p37), tại máy | 554/554 | Bản xem trước thao tác khớp P36 | 708 cảnh trước thao tác. B từ 144 còn 143 sau lựa chọn | Chưa có nhãn độc lập | 489 dòng và 30 chặn trước thao tác. Sau mô phỏng còn 479 dòng và 20 chặn. Chưa đo phút tác giả | Không tạo dự án từ A–E. Kiểm riêng mẫu tổng hợp trên SQLite | G1 chưa đạt |
| [P36 · A–E](p35-p37.md), so với `393bb018` tại máy | Bộ 554 trang | Chỉ 37 dòng ở E đổi phân loại | E khớp 15/15 nhãn, 22/22 dòng lời và 7/7 chỗ nối | Cả 15 nhãn vẫn phải duyệt | 511 → 489 dòng, 30 chặn. Chưa đo phút | Kiểm riêng bằng mẫu tổng hợp | Chưa đủ PDF3 |
| [P35 · A–E](../feature-film-screenwriting/g0-g1-96d16c6f.md#g1) · `96d16c6f` | 554/554 | Chưa chấm độc lập | D giữ cảnh báo dòng 313 | D còn 77 dòng cần duyệt sau 20 xác nhận thứ tự | 511 dòng, 30 chặn trước thao tác. Chưa đo phút | Không ghi dự án từ A–E | Hồi quy khớp |
| [P34 · A–E](p32-p34.md#kết-quả-p34-trước-thao-tác), Chrome 159 ngoại tuyến, nền `84464e99` | 554/554 | Giữ toàn bộ 25.143 dòng nguồn | 708 cảnh, 4.176 lượt đề xuất, thêm 7 lượt | Đã đối chiếu 279/279 dòng hết cờ, không thấy lỗi mới. Chưa có nhãn độc lập. | Trước thao tác 790 → 511, 30 chặn, 127 → 97 lượt có cờ. Chưa đo phút. | Không ghi dữ liệu, hủy và trở về bản cũ | 5/5 đạt 80%. G1 còn mở. |
| P34 · Mẫu VI, EN và trộn, Chrome 159, SQLite cách ly | 3 × 3 trang, bộ dài 115/115/65 | Tên và dấu khớp cả hai bản | 3/3 cảnh mỗi mẫu ngắn. Đủ người, chỉ dẫn và lời nối trang | Giữ cả 9 dòng chỉ lưu nguồn mỗi mẫu | 26/26 PDF trên cả hai giao diện. 3 mẫu giảm từ 2 xuống 0, duyệt lại và hoàn tác được. Chưa đo phút. | Lưu, mở lại và xuất v1 cùng bản sửa khớp. Thử lại sau mất phản hồi không tạo trùng | Đạt tại máy. Chờ staging. |
| [P33 · Staging](p32-p34.md#tích-hợp-và-kiểm-tra-p33), Chrome, `430fb4b7` | 2/2 | Unicode 0 cờ, VNI 3 cờ trước chọn, 0 sau chọn | 2/2 cảnh, 2/2 lượt | Đúng người và câu cuối | Đổi cách đọc, hoàn tác, xác nhận lại. Chưa đo phút. | Hủy trước tạo dự án | Đạt đến bản xem cuối |
| [P33 · A–E](p32-p34.md#kết-quả-p33-trước-thao-tác), Chrome 159 ngoại tuyến, P32 `cdb03310`, nền PR `d108643b` | 554/554 | 542/542 vùng khớp bản in, giữ 10 vùng biên | Giữ 708 cảnh và 4.169 lượt đề xuất | Đối chiếu 703/703 dòng hết cờ, không phát hiện sai lệch mới. Chưa có nhãn độc lập. | Trước thao tác 1.493 → 790 dòng, 30 chặn, 297 → 127 lượt có cờ. Chưa đo phút. | Hủy trước khi lưu | Đạt 80% ở A–C. D và E còn thiếu 163 và 9 dòng. G1 còn mở. |
| P33 · PDF tổng hợp, Chrome 159, SQLite cách ly | VI 115, EN 115, trộn 65 | 134/134 phép đổi VNI đúng. Cặp cùng chữ trích xuất giữ đúng cảnh báo theo số ô in. | 48/48 lượt P01, 7/7 lượt P19 | Khớp tên và ranh giới theo mẫu | Chưa đo phút | Mở lại, xuất v1 và bản sửa của cả ba mẫu | Đạt trên mẫu tổng hợp |

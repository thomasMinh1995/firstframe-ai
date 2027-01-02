# Mực · G8 · Hướng dẫn theo thao tác

## [Nhắc trong Thực hành](pr-4-body.md) · Refs #22

`feat/muc-practice-reminders` → `dev` từ `e03cb3450675be453e0091dd0fa93f654a9786fe`, sau #1033. Dự toán 250–410 dòng. Bản thử Workspace staging, giữ #22 mở.

Nhắc một lần khi chọn lệch cùng đích hai lần hoặc dừng 30 giây. Giữ nguyên bước, con trỏ, nháp và quyền bỏ qua. Chỉ lại theo dữ kiện hiện tại của FirstFrame. Tắt khi ẩn Mực. Không làm mẫu, gọi AI hoặc lưu hành vi.

Chạy `node tests/muc-reminder.browser.cjs` trên bản thử Chrome. Trước sửa thiếu Chỉ lại, sau sửa phải hiện đúng lúc, hết hiệu lực khi chuyển bước hoặc dừng tour. Kiểm Mực, bàn phím, màn hẹp và bộ frontend theo plan.

1. Dùng câu hướng dẫn và đích thật từ tour Workspace, dữ liệu mẫu trong onboarding.browser.cjs. Nhận diện hai lần chọn cùng bước khác trên Hành trình hoặc lặp lại thao tác chưa đủ điều kiện. Không coi nội dung sáng tác, bấm khoảng trống hay thao tác hệ thống là lỗi.
2. Chỉ trong lúc chờ thực hành bước 1–6. Ngừng đếm khi gõ, dùng IME, bị che bởi hộp thoại, rời tab hoặc chờ xử lý. Lỗi giữ hướng khắc phục của FirstFrame. Gợi ý trên thanh tiến độ và đánh dấu đích khả dụng. Chỉ cuộn hoặc đưa tiêu điểm về khi chọn Chỉ lại. Để sau tắt lời nhắc cho lượt này. Dùng màu, kiểu focus và chuyển động hiện có.
3. Kiểm VI/EN, bàn phím, 320, 390, 1440 px và giảm chuyển động. Kiểm không phát sinh yêu cầu ghi và #1033 vẫn chuyển đúng bước. Chạy `pnpm typecheck && pnpm lint && pnpm test && pnpm build && git diff --check` và bộ Chrome Mực.
4. Dừng nếu nhắc lặp, cướp tiêu điểm, mất nháp hoặc phát sinh lệnh ghi. Ẩn Mực, nếu cần hoàn nguyên riêng PR và kiểm lại tour gốc cùng bản viết. Chưa mở G8a hoặc nhắc ngoài tour.

**Bằng chứng tại máy** · Node 24, pnpm 11, Chrome, Playwright và API giả. Trên `e03cb345`, cả hai chiều rộng 320 và 390 sau 30 giây, lặp bước lệch bằng phím và chạm hai lần khi ý tưởng trống đều thiếu Chỉ lại. Sau sửa, `node tests/muc-reminder.browser.cjs` và `node tests/muc.browser.cjs` kiểm đúng đích, giữ tiêu điểm, tạm ngưng khi gõ IME, chờ máy chủ, mở hộp thoại, bỏ qua và đặt lại khi sang bước mới. Dùng đồng hồ trình duyệt giả lập, không gửi văn bản cho model.

Bộ Mực 25/25 gồm các nhóm cha. Kiểm EN chỉ dùng bàn phím qua Help → Next → Practice → Show me again → Escape, Tab và focus tại 1.440 px. Kiểm VI trên màn hẹp, giảm chuyển động, quyền Để sau và tự chuyển sau khi làm đúng. Màu có sẵn trên nền thanh tiến độ, tỷ lệ chữ 5,95:1, nút phụ 8,48:1, chữ nút chính 9,84:1, focus 5,66:1. Bản tắt `node tests/muc.browser.cjs --disabled` 4/4 và `node tests/onboarding-seven-steps.browser.cjs` 67/67. Chuyển nhãn Mực nhắc vào từ điển VI/EN sau khi kiểm giao diện phát hiện chữ viết trực tiếp. Chạy lại toàn bộ chuỗi frontend đạt, gồm 64 bộ kiểm. Bộ `node tests/screenplay-mobile.browser.cjs` 62/62 với SQLite tạm mới tại 320 và 390 px.

## [Tự chuyển khi Thực hành](pr-3-body.md) · Refs #22

`feat/muc-auto-advance` → `dev` từ `36ee4bdb6f1c58c0bb98461a55a62abfb99506dd`, sau #1032. Dự toán 280–440 dòng. Thử riêng trong Workspace staging khi Mực hiện, chưa mở G8a. Giữ xem trước thủ công, nút quay lại, bỏ qua và tour mẫu Vải đầu mùa.

1. Kiểm đúng phiên và đích theo bảng 7 bước bên dưới. Nhận kết quả tạo, phân tích, tạo khung và nhận khung từ FirstFrame. Chờ Xong và xác nhận lưu khi sửa khung. Chỉ chuyển khi xác nhận được nguồn dàn cảnh. Không suy ra thành công từ dữ liệu có sẵn.
2. Khi sửa nội dung cảnh, hiện bước Lưu ngay trên thanh tiến độ để giữ tiêu điểm. Chờ hết IME và xác nhận lưu tương ứng. Không thêm yêu cầu AI, ghi dữ liệu hoặc hẹn giờ tự lưu. Giữ màu, viền và phím tắt hiện có.
3. Chạy `node tests/muc-auto.browser.cjs` với dự án giả, Chrome và Playwright. Trước sửa vẫn chờ nút tiếp tục, sau sửa tự chuyển đúng một bước. Kiểm phản hồi muộn, ẩn Mực, lỗi, thiếu nguồn, đổi dự án, chỉnh sửa tiếp và giới hạn di động. Chạy bộ Mực, tour gốc khi tắt cờ, mobile với SQLite tạm và `pnpm typecheck && pnpm lint && pnpm test && pnpm build && git diff --check`.
4. Dừng nếu chuyển sai bước, mất nháp hay ghi thêm. Ẩn Mực để về tour thủ công. Hoàn nguyên riêng PR này nếu cần và kiểm lại hành trình của #1032.

**Bằng chứng tại máy** · Node 24, pnpm 11, Playwright và Chrome 159. Trên `36ee4bdb`, ca thực hành vẫn chờ ở các điểm vào bước 2, 5 và 6. Bản đầu còn bỏ mất xác nhận sau khi thử lưu lại. Giữ thông tin lần sửa trong bộ nhớ đến khi nhận bản lưu đúng hoặc hủy phiên. Tách dữ liệu nguồn do máy chủ trả về khỏi nội dung gửi lên trong dự án giả. Kiểm chuỗi tạo → làm rõ → đề xuất → nhận, lưu sau Xong, phản hồi trễ sau thoát, sửa trong lúc chờ, IME, lỗi rồi thử lại, hủy, chuyển dự án và ẩn Mực.

**Kết quả** · `node tests/muc.browser.cjs` đạt 16/16 gồm cả nhóm cha, bản tắt 4/4. Tour thủ công 67/67. 64 bộ kiểm frontend, kiểm kiểu, lint, build và diff đạt. Tour khi viết có một ca T4 chọn cảnh ở 1440 px quá hạn khi mở trang, ca đó đạt khi chạy riêng với cùng giới hạn. Bộ trình viết di động lần đầu quá hạn khi mở điều hướng ở 320 px, chạy lại riêng bản cuối với SQLite mới đạt 62/62, giữ nguyên giới hạn. Kiểm chuyển bước bằng dữ liệu giả, không gọi model hoặc viết vào dự án thật. Chưa nghiệm thu toàn bộ G8a.

**#1033 · Bước 4 → 5** · CI phát hiện lỗi sau khi nhận khung lần đầu. Tái hiện 4/10 lượt trên `ea47ef04`. Workspace lấy lại tiêu điểm sau khi Mực đã mở Dàn cảnh, khiến tour tạm dừng. Đợi Workspace chuyển xong rồi mới mở bước mới. Ca mô phỏng khung hình chậm sai thứ tự 2/2 lượt trước sửa, đạt 10/10 lượt sau sửa. Giữ nguyên thời hạn kiểm thử.

## [Mực chỉ vị trí](pr-2-body.md) · Refs #22

`feat/muc-guided-target` → `dev` từ `4a2f53c5ca36161e7d452f1c78034384568c90c2`. Dự toán 270–420 dòng gồm kiểm thử và tài liệu. Mở rộng riêng bản thử staging #1028, chưa mở G8a. Giữ nội dung Workspace, tour 7 bước và liên kết Vải đầu mùa. Không thêm lời nhắc hay gọi AI.

1. Bám vùng sáng của tour và ưu tiên nút hoặc ô nhập đúng bước. Khi chọn Chỉ chỗ hoặc Thực hành, chỉ đánh dấu đích FirstFrame đã đưa tiêu điểm tới. Không tự bấm, lưu hay đổi bước.
2. Dùng lại Mực Indigo và Peach, không chắn thao tác hay chiếm Tab. Cập nhật khi cuộn, xoay màn hình. Thiếu chỗ thì giữ viền. Tôn trọng giảm chuyển động và Ẩn Mực. Khi rời đích, bỏ chỉ dẫn và giữ vị trí tác giả đã đặt.
3. Chạy `node tests/muc.browser.cjs` với Playwright, Chrome và dự án giả ở 320, 390, 1440 px. Đỏ khi thiếu Mực bên đích, xanh khi chuyển bước, thực hành, điều hướng, trở về mà không ghi. Kiểm bản tắt với `--disabled`, tour viết, màn hình nhỏ và chuỗi kiểm frontend như phần 1.
4. Dừng nếu che đích, mất tiêu điểm hay ghi dữ liệu. Có thể ẩn Mực ngay. Rút phần chỉ dẫn bằng PR hoàn nguyên phần 2, giữ tour và pet phần 1. Kiểm đúng bản triển khai trên staging.

**Kiểm tại máy** · Chrome 159, Playwright, API giả và SQLite tạm. Trên `4a2f53c5`, cả ba cỡ màn hình đều thiếu Mực bên vùng sáng. Lượt đầu sai mốc Làm rõ khi xem lại kịch bản và mất vùng sáng ở ô ý tưởng trống. Giữ mốc đầu phần khi xem lại, cho thẻ hướng dẫn cuộn khi ô nhập cao và đo lại lúc đổi chiều. Bản sửa đạt 7/7 kiểm Mực, 37/37 tour khi viết, 67/67 tour 7 bước và 4 ca hướng dẫn theo ngữ cảnh. Bản tắt đạt 4/4. Số liệu Node gồm cả nhóm cha. Hồi quy trình viết di động 62/62 trên bản trước chỉnh hình học hộp thoại, các ca này không mở tour.

**Đối chiếu trực quan** · Ở 390×844 px, Mực 46×46 px dịch từ (130, 261) đến (225, 405), cách vùng sáng 10 px và phía trên thẻ hướng dẫn. Kiểm chuyển động mặc định và giảm chuyển động, đổi chiều 1440 xuống 320 px, giữ vùng chọn, phím Tab, chạm, thoát và ẩn Mực. Dùng viền Indigo trên nền giấy và lớp Peach bên trong. Tương phản màu viền `#383e79` trên giấy `#fffdf7` khoảng 9,68:1. Chưa nghiệm thu bằng trình đọc màn hình.

**Hồi quy #1032** · CI của `30a8fe73` không thấy Mực cạnh ô ý tưởng khi Thực hành ở 320 px. Giữ nguyên ca đó. Trên cùng mã, tái hiện khi khung nhìn 320×524 hoặc 320×470 không đủ chỗ cho 46 px. Thử tiếp cỡ 32 rồi 20 px, bỏ dấu chỉ ở cỡ nhỏ nhất. Kiểm Mực đạt 8/8, gồm ca mới. Ở chiều cao 568, 524 và 496 px, đo được Mực lần lượt rộng 46, 32 và 20 px. Không đổi thao tác hoặc lịch tự lưu.

## [Bản thử trên staging](pr-1-body.md) · Refs #22

`feat/muc-staging-tour` → `dev` từ `bd9777fdcb12b3798aedd3e5854f97989b528bc0`. Dự toán 330–450 dòng. Phạm vi thử riêng trước G8a, giữ điều kiện G0, G2 và ba hành trình. Dùng lại nội dung Workspace, tour 7 bước và liên kết mẫu Vải đầu mùa. Không thêm model, dữ liệu dự án hay theo dõi hành vi.

1. Chỉ bản dựng staging bật `NEXT_PUBLIC_MUC_TRIAL=true`. Mực hiện khi Workspace sẵn sàng. Mở Hướng dẫn bằng Mực hoặc nút cũ. Giữ nguyên đường tiếp tục, thực hành và thoát tour. Mực nhường chỗ cho bảng hướng dẫn và hộp thoại.
2. Cho ẩn, hiện và đặt lại vị trí. Kéo chuột, cảm ứng hoặc dùng mũi tên. Không mở tour sau khi kéo. Giữ vị trí trong màn hình khi đổi kích thước, nhớ lựa chọn cục bộ, vẫn dùng được khi trình duyệt chặn lưu. Dùng màu Indigo, Peach và giấy hiện có.
3. Trong frontend cách ly chạy `node tests/muc.browser.cjs` trên 320, 390, 1440 px bằng Playwright với dự án giả từ onboarding. Đỏ khi thiếu nút, xanh khi mở tour và quay về được, không ghi dự án. Kiểm thêm bản tắt với `--disabled`, tour viết và màn hình nhỏ với SQLite tạm.
4. Chạy `pnpm typecheck && pnpm lint && pnpm test && pnpm build && git diff --check`, kiểm deploy/staging/tests và tổng diff. Dừng nếu mất nháp, sai tiến độ hoặc xuất hiện trên bản thường. Có thể ẩn tại trình duyệt. Để rút thử nghiệm, bỏ cờ ở bản dựng staging và dựng lại qua PR. Sau merge kiểm đúng SHA và giao diện staging.

**Đối chiếu tại máy** · Trên `243a7b93`, cả ba kích thước thiếu nút. Bản đầu gắn trong tiêu đề bị cắt bởi `clip-path`. Đưa nút ra sau tiêu đề theo thứ tự Tab. Trên Chrome 159, thử chuột và cảm ứng, tải lại, phím mũi tên, Enter, Space, Escape, đổi kích thước, giữ vùng chọn 1–5 khi rời tour và chế độ chặn lưu. Bản thử đầu đạt 5/5, bản tắt 4/4 theo báo cáo Node, gồm cả nhóm cha. Tương phản chữ nút phụ 8,48:1 và viền focus trên nền giấy 6,47:1. CI kiểm bản thường và bản thử song ngữ riêng.

**Hồi quy khi quay lại viết** · Mẫu T3 VI của `tour-writing.browser.cjs`, đã lưu, bước 3. Lượt đầu trượt tại 390 px khi bấm Bỏ qua hướng dẫn. Trong ba lần đo lại, hai lần từ 243 về 0 px và một lần về 243 px. Cả ba giữ tiêu điểm và vùng chọn 1–3. Trên 320 và 1440 px, độ lệch 0 px. Khi cuộn tới nút Hướng dẫn trước khi nhấn, trường còn trong khung nhìn và sự kiện cuộn có thể ghi đè vị trí. Giữ mốc lúc nút ở ngoài màn hình, kiểm cả trường hợp chờ cuộn xong rồi bấm. Mở bằng Mực tại chỗ dùng vị trí hiện tại. Sau sửa, ba lần tại 390 px đều trở về 243 px. 320 px trở về 384 px, 1440 px trở về 0 px. Cả năm lần giữ tiêu điểm, vùng chọn 1–3 và trạng thái Đã lưu. Giữ ngưỡng dưới 3 px và kiểm riêng G8a.

**Màn hình thấp** · Lượt tour mở rộng phát hiện Mực che ô nhập ý tưởng và lối vào lịch sử ở 320×260. Khi màn hình cao tối đa 400 px và có thanh tiến độ, tạm ẩn Mực, giữ nguyên tùy chọn. Mực hiện lại khi hết thanh tiến độ hoặc khi có đủ chỗ. Thêm hai thao tác này vào bộ kiểm Mực, đạt 6/6 gồm nhóm cha.

**Đề xuất ngày 30/12/2026** · [Master Plan](../feature-film-screenwriting/plan.md) · [Tour nền](../tour-vai-dau-mua/plan.md) · [Ma trận U1–U6](../feature-film-screenwriting/acceptance.md#tour-tests). Chưa triển khai G8. Có thể làm G8a song song với G3 sau khi phần đọc G2 và tour nền đạt. Không phụ thuộc hồ sơ G7.

## 1. Một điểm vào, ít chữ

Bấm Mực để mở **Hướng dẫn**, **Đến chỗ cần xem** khi có đích, hoặc **Cài đặt**. Mỗi bước chỉ có tên thao tác, một câu mô tả mục đích và một đích được làm nổi bật. Ví dụ **Chọn cảnh** — “Mở cảnh có câu bạn muốn sửa.” Giữ lối Hướng dẫn sử dụng khi ẩn Mực.

| Chế độ | Hành vi |
|---|---|
| Đồng hành | Trong tour, tự di chuyển, chỉ dẫn và nhắc. Ngoài tour chỉ chủ động nếu đã bật riêng G8c. |
| Yên lặng | Chỉ dẫn khi được gọi, không tự ngắt lúc viết. Đề xuất làm mặc định trong pilot. |
| Tắt | Ẩn pet, dừng theo dõi trợ giúp và bộ đếm. Giữ tour gốc, checklist, phân tích và duyệt của FirstFrame. |

Cho kéo bằng chuột hoặc chạm, di chuyển bằng bàn phím và đặt lại vị trí. Phân biệt kéo với bấm. Nhớ vị trí nghỉ trong vùng nhìn thấy theo kích thước màn hình. Khi đang hướng dẫn, Mực né ô nhập, vùng chọn, bàn phím ảo và nút đích. Nếu tác giả kéo đi, tôn trọng vị trí mới, chỉ giữ viền đích đến bước sau. Khi hết hướng dẫn, về vị trí nghỉ. Không đủ chỗ thì thu gọn ở mép.

## 2. G8a · Tour tự chuyển bước

Dùng chung danh sách bước của tour hiện có. Mỗi bước khai báo mã kỹ năng, phiên bản hướng dẫn, mô tả VI/EN, điều kiện bắt đầu, đích theo trạng thái, tín hiệu thành công, cách nhắc, mẫu và cách quay lại. Kiểm cả tình huống tính năng không khả dụng.

<a id="g8-handoff"></a>

### Kiểm chuyển tiếp trước G8a

[Tour mẫu #980](https://github.com/thomasMinh1995/firstframe-ai/issues/980) và tour bảy bước trong Workspace lưu tiến độ riêng. [#982](../sample-tour-material/plan.md) và [#987](../sample-tour-page/plan.md) đã hỗ trợ mở mẫu trực tiếp. [#985](../tour-writing-return/plan.md) hỗ trợ quay về đúng vị trí viết. [#993](#g8-entry-993) đã thêm lối vào từ Hướng dẫn. Còn nghiệm thu cả ba hành trình.

| Hành trình trên cùng SHA | Điều kiện đạt |
|---|---|
| Mở trực tiếp `/sample/tour` | Đọc bốn cảnh, chọn từng kết thúc, mở đúng PDF. Tải lại giữ tiến độ phiên. Thử khi không lưu được. Không gọi AI, gửi nội dung sang API dự án hay ghi thư viện. |
| Workspace → Hướng dẫn → mẫu ở thẻ riêng → quay về | Thử với bản sửa dở và tour tạm dừng. Nếu thiếu lối vào, ghi bị chặn. Đóng thẻ mẫu phải giữ đúng dự án, cảnh, vùng chọn, con trỏ, nội dung, trạng thái lưu và bước đang chờ. So với lượt đối chứng có cùng lịch tự lưu. |
| Thực hành trong Workspace → thoát → tiếp tục | Thử khi đang lưu, lưu lỗi và lưu thành công. Giữ nháp, phục hồi tiêu điểm. Chỉ thao tác thật đúng phiên, dự án và nguồn mới được chuyển bước. Mở mẫu, tải PDF mẫu hoặc quay về không tăng thành thạo, không tạo lượt ghi thêm. |

- [ ] Ghi kết quả riêng từng hành trình, SHA, ngôn ngữ VI/EN, 320/390/1.440 px, bàn phím, trạng thái lưu và số yêu cầu ngoài dự kiến. Kiểm tour gốc khi tắt Mực. Nếu mất nháp, sai dự án hoặc chuyển bước giả thì dừng và giữ nguyên quyền viết tay.
- [ ] Chỉ mở G8a khi các ca nền đạt và G2 phần đọc đã qua. Khi triển khai Mực, dùng lại [U1–U6](../feature-film-screenwriting/acceptance.md#tour-tests), gồm U5a/U5b tại G8b. Các ca nền chưa chứng minh Mực đã đạt.

<a id="g8-t3-scroll"></a>

**T3 · Thoát tour khi đang viết** · [Báo cáo #1003](https://github.com/thomasMinh1995/firstframe-ai/pull/1003) ghi hai lần lệch vị trí cuộn khi bỏ qua ở 390 px trên dữ liệu giả. [Bộ kiểm trình duyệt #998](https://github.com/thomasMinh1995/firstframe-ai/actions/runs/53128922530/job/164520776857) đã qua `tour-writing`. Còn kiểm trực tiếp trên bản nghiệm thu, trước khi mở G8a.

| Báo cáo ngoại tuyến | Kết quả ban đầu | Chạy lại | Kết luận |
|---|---|---|---|
| [#1012](https://github.com/thomasMinh1995/firstframe-ai/pull/1012) | Báo cáo tour 37/37 | Không có ghi nhận chạy lại | Bằng chứng trên fixture QA |
| [#1015](https://github.com/thomasMinh1995/firstframe-ai/pull/1015) | T3 trượt vị trí cuộn | Chạy lại toàn bộ trên fixture mới, tour 37/37 | Giữ cả hai lượt. Chưa xác định nguyên nhân. Mobile 62/62 là bộ riêng |

- [ ] **T3 bắt buộc trước G8a** · Ghi từng lượt, kể cả lượt trượt, theo SHA, fixture, ngôn ngữ, chiều rộng, cách thoát, trạng thái lưu, vị trí cuộn trước và sau, tiêu điểm và vùng chọn. Khi lệch, ghi chênh lệch rồi thử lại cùng điều kiện trước khi thay fixture. Báo cáo #1015 chưa nêu chiều rộng khi trượt.
- [ ] Ở 390 px, chọn một đoạn trong cảnh đang viết, ghi vị trí cuộn, tiêu điểm và vùng chọn. Mở bước 3 rồi chọn **Bỏ qua hướng dẫn**. Sau khi giao diện ổn định, đối chiếu [T3](../../../frontend/tests/tour-writing.browser.cjs). Đúng cảnh, tiêu điểm, vùng chọn, bản nháp và độ lệch cuộn tuyệt đối dưới 3 px. Tải lại vẫn ở trình viết.
- [ ] Lặp ở 320 px với **Đóng hướng dẫn** và 1.440 px với Escape. Ghi kết quả VI/EN, trạng thái lưu và số lần ghi so với đối chứng. Nếu lệch, giữ G8a đóng và ghi bước tái hiện. Kiểm riêng cả ba hành trình bên dưới.

<a id="g8-entry-993"></a>

### Phiếu #980 · Lối vào từ Workspace

[#993](https://github.com/thomasMinh1995/firstframe-ai/pull/993) đã vào [dev `880021eb`](https://github.com/thomasMinh1995/firstframe-ai/commit/880021ebc0ccd78fe96a4542f1f8a42d539b0791). [Staging T2](../sample-tour-entry/plan.md) đã đạt. [Bài kiểm hai thẻ](../../../frontend/tests/sample-tour.browser.cjs) bao phủ lối vào, nháp khi lưu lỗi, vùng chọn và trạng thái tour tạm dừng. Báo cáo PR ghi 37/37 ca quay lại trình viết và 62/62 ca di động. Giữ riêng từng bộ thử. Chưa có kết luận cho cả ba hành trình trên cùng bản triển khai.

Ghi SHA squash, SHA thực chạy, người kiểm, ngôn ngữ, kích thước và mã bằng chứng. Kiểm đủ ba hành trình [trên cùng bản](#g8-handoff). Nếu thiếu lối vào, đánh dấu bị chặn. Không dùng URL trực tiếp thay cho thao tác từ Hướng dẫn.

| Ca | Bằng chứng cần lưu | Kết quả nghiệm thu trên cùng SHA |
|---|---|---|
| Mở trực tiếp | Đúng cả hai PDF theo lựa chọn. Thử tải lại, bộ nhớ phiên bị chặn và lỗi tải. Không ghi dự án. | Chưa xác minh |
| Từ Hướng dẫn | Mở thẻ riêng bằng bàn phím hoặc chạm. Đóng thẻ rồi đối chiếu bản sửa dở, cảnh, con trỏ, trạng thái lưu và bước đang chờ. | Chưa xác minh |
| Thoát và tiếp tục | Đối chiếu lúc đang lưu, lưu lỗi và đã lưu. Không phát sinh ghi thêm, chuyển bước giả hay tăng thành thạo do xem mẫu. | Chưa xác minh |

Đăng nhập giả lập chỉ chứng minh luồng thử. Nếu mất nháp hoặc sai dự án, dừng, giữ lối viết tay và kiểm lại trường hợp lỗi. [#980](https://github.com/thomasMinh1995/firstframe-ai/issues/980) đã đóng ngày 01/01/2027. Ghi riêng kết luận ba hành trình, kể cả khi CI xanh. Mực vẫn chờ G2 phần đọc.

<a id="tour-events"></a>

### Tín hiệu hoàn thành từng bước

[Trạng thái tour hiện có](../../../frontend/app/onboardingState.ts) đã theo dõi `create`, `analyze` và `plan`. Bảng sau là hợp đồng đề xuất cho chế độ **Thực hành**. FirstFrame xác nhận kết quả, Mực hiển thị bước tiếp theo. Mỗi dòng cần cả kết quả đúng và đích kế tiếp đã sẵn sàng.

| Bước và mô tả ngắn | Tín hiệu cho phép chuyển | Giữ nguyên bước khi |
|---|---|---|
| 1 · Dự án mới — Tạo nơi viết | `create` thành công, ID dự án trả về được mở đúng theo lần tạo → Chất liệu | Mới mở bộ chọn, hủy tạo hoặc chuyển sang dự án có sẵn |
| 2 · Chất liệu — Đưa ý tưởng vào | `analyze` hoàn tất với bản chất liệu còn hiệu lực, có thể mở Làm rõ → Làm rõ | Chỉ mới nhập chữ, đổi chất liệu khi đang phân tích hoặc nhận lỗi |
| 3 · Làm rõ — Chọn điều muốn giữ | `plan` trả về khung có thể xem cho đúng lựa chọn vừa gửi → Story plan | Chỉ chọn câu trả lời hoặc nhận kết quả từ lựa chọn cũ |
| 4 · Story plan — Chốt khung truyện | Tác giả nhận khung hoặc hoàn tất sửa khung hiện có, lưu đúng phiên bản và đủ điều kiện dàn cảnh → Dàn cảnh | Chỉ xem đề xuất, đóng ô sửa khi chưa lưu hoặc còn lỗi |
| 5 · Dàn cảnh — Giữ nguồn để viết | Bản dàn cảnh hợp lệ được lưu làm nguồn, hoặc tác giả chọn lại đúng nguồn đã lưu → Viết & sửa | Còn thiếu cảnh, thiếu diễn tiến hoặc chỉ mở hộp đối chiếu |
| 6 · Viết & sửa — Sửa một câu | Tác giả chọn đúng cảnh và thực sự sửa nội dung. FirstFrame ghi nhận bản sửa cục bộ hợp lệ, ghi nhớ mã lần sửa → Lưu | Mới khởi tạo, chỉ chọn cảnh, còn nhập IME hoặc xem mẫu |
| 7 · Lưu — Kiểm tra bản vừa sửa | Máy chủ xác nhận đúng lần sửa ở bước 6 hoặc bản mới hơn có chứa thay đổi đó, không còn nháp chờ → hoàn tất | Nhãn Đã lưu từ bản trước, đang lưu, lỗi, xung đột hoặc còn sửa mới |

**Chống chuyển nhầm** — Đối chiếu phiên tour, bước, mã thao tác, dự án, đích và phiên bản nguồn. Riêng bước 1 cho phép đổi sang ID mới do chính lần tạo trả về. Chỉ tiêu thụ một lần. Khi đích chưa sẵn sàng, chờ hoặc chỉ cách khắc phục. Bước 6 kiểm thao tác sửa tại máy, bước 7 kiểm ghi thành công. Nếu tự lưu trả về sớm, đối chiếu biên nhận khi vào bước 7. Không cần gõ lại. Không đếm việc chỉ xem, làm mẫu hoặc bỏ qua là thành thạo.

Đổi dự án ngoài bước 1, đổi bản nguồn, thoát hoặc tải lại sẽ hủy lượt chờ cũ. Khi tiếp tục, kiểm trạng thái thật để chọn bước phù hợp. Không tự gọi `analyze` hoặc `plan`. Nếu tác vụ không khả dụng, giữ lối chỉ xem và thoát. Kiểm [U2](../feature-film-screenwriting/acceptance.md#tour-tests) cho từng dòng.

| Trạng thái | Phản ứng của Mực |
|---|---|
| Bắt đầu | Chụp vị trí trở về. Chờ đích thật sẵn sàng rồi cuộn vừa đủ, tô viền và đậu cạnh đích. Không chiếm tiêu điểm khi tác giả đang nhập. |
| Thực hành | FirstFrame xác nhận đúng tác vụ, dự án, đích và lần thực hiện. Chỉ bước xác nhận ghi mới yêu cầu biên nhận lưu theo bảng trên. Tự sang đúng một bước, không yêu cầu bấm Tiếp. Bỏ sự kiện trùng, cũ, xem mẫu và thao tác ngoài phạm vi. |
| Gặp khó | Trong chế độ Đồng hành, thử nhắc một lần sau 2 lần sai cùng thao tác hoặc 30 giây không tiến triển. Không đếm lúc gõ, dùng IME, ẩn tab, chờ máy chủ hoặc có hộp thoại khác. Lỗi hệ thống chỉ đưa lối thử lại. |
| Vẫn chưa làm được | Sau một chu kỳ nữa, tự minh họa một lần nếu đã cho phép làm mẫu. Có thể dừng ngay. Dùng dữ liệu mẫu cách ly, không bấm điều khiển thật, không gửi yêu cầu hoặc thay tiến độ. |
| Thử lại | Trả nguyên vị trí, nháp và bước cũ. Chờ tác giả tự làm. Không lặp nhắc vô hạn. Cho xem lại, bỏ qua hoặc thoát. |
| Đóng | Hủy hẹn giờ, chuyển động và viền. Nếu chỉ xem, trả tiêu điểm, cuộn và con trỏ. Nếu đã thực hành, giữ nơi đang làm. Escape đóng đúng lớp trên cùng. |

**Thành thạo** — Thử coi hai lần thành công độc lập, không cần nhắc hoặc mẫu, là đủ để rút gọn lần hướng dẫn sau. Lưu theo người, kỹ năng và phiên bản hướng dẫn. Chỉ giữ mức và bộ đếm tối thiểu. Nếu bước đổi hoặc người dùng gặp khó trở lại, đưa riêng bước đó vào lần sau. Giữ **Xem đầy đủ** và **Đặt lại**. Bỏ qua hướng dẫn không bỏ qua thao tác bắt buộc của sản phẩm. Tách hoàn toàn tiến độ trong thẻ mẫu.

## 3. G8b · Chỉ đến đúng nguồn

FirstFrame xác định thẻ kế hoạch, cảnh, khối và phiên bản từ [checklist và kết quả phân tích](../story-memory-continuity/plan.md). Mực chỉ nhận mã tác vụ, mã đích được phép, trạng thái và nhãn ngắn. Không đọc toàn bộ kịch bản, tự gọi model, chấm chất lượng, duyệt hoặc ghi vào dự án.

- Khi người dùng chọn **Đến chỗ cần xem**, kiểm quyền, phiên bản và đích trước khi cuộn. Mở đúng thẻ hoặc cảnh, làm nổi bật đoạn gốc. Tác giả chọn xem đề xuất hay quay lại.
- Khi đích cũ, bị xóa hoặc đổi dự án, dừng và cho trở lại danh sách. Không tìm gần đúng theo tiêu đề. Nếu tắt AI, giữ điều hướng đến nguồn trực tiếp còn hợp lệ.
- Theo [hai quyết định G4](../feature-film-screenwriting/acceptance.md#g4-decisions), nếu G4b chưa đạt K3 hoặc vừa tắt, hủy đích ngữ nghĩa và mọi lời nhắc liên quan. Giữ đích trực tiếp G2 và đề xuất G5 được phép. Mực không tự khởi động lại phân tích.
- Khi tắt Mực, FirstFrame vẫn hiển thị lý do, nguyên văn, sửa, duyệt, bỏ qua và hoàn tác. Nếu chưa có kết quả, không ngụ ý đã rà toàn bộ.

<a id="u5-critic"></a>

### U5 · Điều hướng một góp ý qua ba nguồn

**Ca kiểm G8b, chưa nghiệm thu.** Dùng ba thẻ cùng phần trong Story Plan. Thẻ 3 là đích sửa, thẻ 1 và 2 là ngữ cảnh theo thứ tự đọc. FirstFrame kiểm tra quyền và phiên bản, phân vai từng nguồn. Mực chỉ dẫn theo lựa chọn của tác giả. Không dùng thứ tự xuất hiện trong bản thảo để đoán đích sửa.

| Thao tác kiểm | Kết quả cần thấy |
|---|---|
| **U5a · Nháp ngoài nguồn.** Để một câu chưa lưu ở trình viết kịch bản, chọn một cụm từ. Giữ nguyên đầu vào của góp ý Story Plan. Mở cùng góp ý lần lượt từ thẻ 3, 1 và 2. | Cùng một góp ý. Danh sách luôn hiện **Sửa · 3** trước **Đối chiếu · 1** và **Đối chiếu · 2**. Không lộ mã thẻ nội bộ. |
| **U5a** · Dùng bàn phím hoặc chạm để chuyển 3 → 1 → 2 rồi quay lại. | Mỗi lần chỉ làm nổi bật nguồn vừa chọn. Xem ngữ cảnh không đổi đích sửa. Khi trở về, giữ nguyên nháp, vùng chọn, con trỏ, tiêu điểm và vị trí cuộn. |
| **U5b · Nháp thay đổi nguồn.** Sửa một thẻ Story Plan hoặc câu trả lời làm căn cứ, chưa lưu. Lặp với trường khác của cùng bản nguồn dù ba đoạn trích vẫn khớp. Thử trước khi mở, khi đang xem và khi đang chờ chuyển thẻ. | Ngay khi đầu vào thay đổi, FirstFrame báo **Cần xem lại**. Chặn cả ba đích và mọi lệnh sửa từ góp ý cũ. Mực hủy chỉ dẫn, viền và lượt chờ. Giữ chữ, vùng chọn và tiêu điểm. Mực không yêu cầu lưu, bỏ nháp hay gọi lại Critic. FirstFrame giữ nguyên cơ chế tự lưu. |
| **U5b** · Hoàn tác về đúng bản cũ hoặc lưu thành bản mới. Cho phản hồi cũ đến muộn. | Phản hồi muộn không khôi phục đích. FirstFrame kiểm lại dự án, quyền, phiên bản, căn cứ và đủ ba trích dẫn. Chỉ khi có góp ý hợp lệ cho bản hiện tại và tác giả chọn lại mới mở. Lưu bản mới không tự làm góp ý cũ có hiệu lực. |
| **Cả hai ca** · Lần lượt xóa từng thẻ, thu hồi quyền hoặc đổi phiên bản khi đang xem và khi đang chờ mở. | Hủy điều hướng, bỏ viền và chặn sửa từ góp ý cũ. Không tự chọn thẻ gần nhất hoặc đổi vai nguồn đối chiếu. Không hiện lại nội dung đã mất quyền. |
| Tắt Mực và lặp lại hai ca bằng điều hướng của FirstFrame. Tắt AI với góp ý đã lưu. | U5a vẫn mở được nguồn hợp lệ. U5b vẫn bị chặn. Điều hướng không phát sinh lượt ghi, duyệt, đánh dấu xong hay gọi model. |

Đối chiếu [điều kiện góp ý hiện hành](../../../frontend/app/Workspace.tsx) và [ca nháp chưa lưu](../../../frontend/tests/feedback-target-reading.browser.cjs). Phân biệt hai ca theo dữ liệu đầu vào mà FirstFrame kiểm tra. Mực chỉ nhận trạng thái và đích đã xác minh.

**Đối chứng [#931](https://github.com/thomasMinh1995/firstframe-ai/pull/931)** — Khi mã thẻ đúng định dạng nhưng sai nội dung, FirstFrame chỉ cho xem nguồn đã xác minh duy nhất của nhận xét tích cực. Mực không chuyển nguồn hiển thị thành đích sửa. Nếu có nhiều nguồn có thể khớp, không chỉ dẫn. Kiểm cả khi tắt Mực và khi nháp đổi trong lúc chờ.

**U5b · Kiểm tự lưu** — Trên cùng dữ liệu thử, dùng đồng hồ giả và cùng lịch gõ. So với lượt tắt Mực. [FirstFrame](../../../frontend/app/projectAutosave.ts) quản lý tự lưu. Mực không gọi `flush`, không đặt lại bộ đếm, trì hoãn hay ép lưu sớm.

- Chỉ mở, đóng hoặc đổi đích trên bản sạch phải phát sinh 0 lệnh ghi. Khi có sửa, thử mở hướng dẫn trước hạn lưu, trong lúc chờ phản hồi và sau khi lưu. Số lần gửi, thời điểm và nội dung chỉnh sửa phải khớp đối chứng. Dùng độ trễ của cấu hình thử, mặc định 1 giây khi đủ điều kiện.
- Thử gõ bằng IME, lưu lỗi, xung đột và phản hồi cũ đến muộn. Giữ nháp mới nhất và đường phục hồi của FirstFrame. Không gửi lại từ Mực. Lưu thành công không tự mở lại đích cũ.

Kiểm riêng U5a và U5b trên VI/EN ở 320, 390 và 1440 px. Ghi SHA, thứ tự nguồn đã chọn, kết quả quay lại và trường hợp bị chặn. Chỉ ghi dữ liệu kiểm thử đã lọc. Kết quả #927 về mở góp ý từ ba thẻ chưa xác nhận hành vi của Mực.

**Khi tác giả quay lại** — FirstFrame cung cấp số cảnh còn mở và danh sách đích còn hợp lệ theo [quy tắc duyệt](../story-memory-continuity/plan.md#intentional-finding). Mực chỉ hiện **Còn 3** và **Xem** trong ví dụ K4h khi người dùng mở trợ giúp. Việc cá nhân có bộ đếm riêng. Không tự đánh dấu xong hay tự duyệt.

- Hủy hẹn giờ và viền ngay khi mục được duyệt, đánh dấu xong hoặc xác nhận **Có chủ ý**. Không nhắc lại chỉ vì FirstFrame diễn đạt khác. Nếu nguồn thay đổi, chờ FirstFrame xác nhận trạng thái và đích mới.
- **Để sau** trong danh sách giữ việc mở qua các phiên. Không tự nhắc trong phiên đó. Khi được gọi vẫn cho quay lại. **Bỏ qua** chỉ ẩn trong phiên. Không chuyển hướng lúc tác giả gõ hoặc khi đang xử lý xung đột. Với **Cần xem lại**, chỉ đến phần đối chiếu, không chỉ nút duyệt cũ.

## 4. G8c · Nhắc ngoài tour, chỉ thử khi có nhu cầu

Ưu tiên thấp hơn G8a–b. Chỉ thử sau khi quan sát người dùng bị kẹt và đồng ý bật. Dùng tín hiệu thao tác thất bại lặp lại hoặc quay lại cùng bước chưa xong. Chờ lâu khi viết không đủ để suy ra khó khăn. Không ghi phím, con trỏ, nội dung hay lịch sử văn phong. Không phát sinh lượt AI riêng.

Thử giới hạn một lời mời cho cùng khó khăn trong phiên, cách ít nhất 10 phút giữa hai lời mời khác nhau. **Để sau** dừng nhắc bước đó trong phiên. Chỉ đưa đến đích sau khi người dùng nhận lời. Hủy ngay khi đổi dự án, tắt Mực hoặc tự xử lý xong. Các mốc thời gian và số lần là giả thuyết cần kiểm, chưa phải cấu hình phát hành.

## 5. Bàn giao

| Phần | Chủ trì và phạm vi | Điều kiện |
|---|---|---|
| G8a | Frontend và QA · vị trí, tiếp cận, trạng thái bước, nhắc, làm mẫu và ghi nhớ | U1–U4, không ảnh hưởng hai tour. Kiểm 320/390 px và desktop, bàn phím, đọc màn hình, giảm chuyển động, IME và đổi ngôn ngữ. |
| G8b | Workspace và QA · nối từng đích đã được phép | [U5a và U5b](#u5-critic), K2 và K1a–K1b nếu có việc riêng. Thêm K4e–K4h khi duyệt nhiều cảnh, K3 chỉ cho đích G4b. Thử tắt G4b khi đang chỉ dẫn, thu hồi nguồn và tắt toàn bộ AI. |
| G8c | Sản phẩm và QA · thử có đối chứng ngoài tour | U6. Đếm số lần nhắc, nhắc sai, tắt, thời gian gián đoạn và tỷ lệ tự hoàn tất. Chỉ đề nghị mở rộng khi giảm số lần bị kẹt và không tăng gián đoạn so với nhóm đối chứng. |

**Khôi phục** — Tách cờ cho pet, hướng dẫn thích ứng và nhắc ngoài tour. Khi che đích, nhảy nhầm hoặc tự thao tác, tắt phần gây lỗi và kiểm lại tour gốc cùng bản viết. Cho xóa tiến độ trợ giúp độc lập. Dự toán 5–9 ngày công cho G8a–b, 2–4 ngày cho thử G8c. Chia từng thay đổi và kiểm thử thành PR độc lập tối đa 499 dòng theo Master Plan.

# Hướng dẫn trong FirstFrame và tour Vải đầu mùa

**Trạng thái #980** · [Tour mẫu](https://github.com/thomasMinh1995/firstframe-ai/issues/980) đã đóng. Trước G8a, xác nhận G2 phần đọc, [ba hành trình](../muc-adaptive-guidance/plan.md#g8-entry-993) và [T3 ở 390 px](../muc-adaptive-guidance/plan.md#g8-t3-scroll). Lưu riêng lần trượt và lần chạy lại như báo cáo #1015.

**Bàn giao #980 · 01/01/2027** · [#982](../sample-tour-material/plan.md) đưa dữ liệu, hai PDF và tiến độ phiên vào dev. [#987](../sample-tour-page/plan.md) cho mở trực tiếp `/sample/tour`. [#985](../tour-writing-return/plan.md) xử lý quay về trình viết trong Workspace. [#993](../sample-tour-entry/plan.md) đã tích hợp lối vào từ Hướng dẫn trên `880021eb`. [Phiếu #993](../muc-adaptive-guidance/plan.md#g8-entry-993) tách ba hành trình trước G8a. Sau tích hợp, kiểm mở trực tiếp, mở từ Hướng dẫn rồi quay về và thoát tour khi đang viết trên cùng SHA.

**Lịch sử trước tích hợp** — Đã triển khai cả hai giai đoạn trong cây làm việc local trên `dev` tại `ffd03d1e5514d4548fae4e7d6b9401e778a4fb82`. Chưa commit, push hoặc mở PR. Bảng chia PR ở phần C dành cho lần tích hợp sau. Nền rà soát ban đầu là `bbd4a870ad3a87b313ff187c0145b14a6c887962`.

**Bổ sung 30/12/2026** — Kết quả bên dưới thuộc tour nền ở local. [G8 · Mực](../muc-adaptive-guidance/plan.md) là phần đề xuất tiếp theo trong [Master Plan](../feature-film-screenwriting/plan.md). Luồng nhập PDF đã tích hợp P01–P24, [P26](../import-screenplay-pdf/p19-p28.md#p26-results) và [P25](../import-screenplay-pdf/p19-p28.md#p25-results) trên dev. [P27 #923](https://github.com/thomasMinh1995/firstframe-ai/pull/923) đã tích hợp, [G1 còn mở](https://github.com/thomasMinh1995/firstframe-ai/blob/9feca6dc06e563d7e65327a0abdc911cc18b3c1a/docs/plans/import-screenplay-pdf/p27.md#L76). Đã giữ các thay đổi tour trong [bản ghép local](../feature-film-screenwriting/plan.md#preserve-local). Cần kiểm lại Escape, IME, tiêu điểm và đổi ngôn ngữ trên cùng SHA với luồng PDF. Tour không tự duyệt dòng sai vai ở P29 ([#926](https://github.com/thomasMinh1995/firstframe-ai/pull/926)) hoặc vượt chặn trang xoay ở P30 ([#928](https://github.com/thomasMinh1995/firstframe-ai/pull/928)). Sau P31 ([#930](https://github.com/thomasMinh1995/firstframe-ai/pull/930)), kiểm lại thao tác với cảnh báo còn hiệu lực. Với P32 ([#932](https://github.com/thomasMinh1995/firstframe-ai/pull/932), đã vào `cdb03310`), kiểm đưa dòng về duyệt, hoàn tác và yêu cầu xác nhận lại khi sửa theo điều kiện an toàn G1. Mực không coi số trang hay mã cảnh tự nhận diện là quyết định của tác giả. Tour không tự duyệt thay tác giả. Đối chiếu [phiếu P27](../feature-film-screenwriting/acceptance.md#g1-after-merge) riêng cho nhập PDF. Tour mẫu dùng dữ liệu dựng sẵn, không chờ P27 hoặc P28. Chưa có kết quả tích hợp G8.

## Kết quả người viết cần đạt

- **Đang viết** — mở Hướng dẫn sử dụng để tìm đúng thao tác khả dụng. Chỉ xem rồi đóng thì trở về chỗ đang viết. Chọn Thực hành thì ở lại đúng nơi vừa chọn. Giữ trợ lý theo ngữ cảnh, tour 7 bước và tiến độ hiện có.
- **Muốn thử trước** — chọn **Thử Vải đầu mùa · Từ ý tưởng đến PDF** ngay cả khi chưa có dự án. Tự đi qua sáu màn của Không gian viết, chọn câu thoại của mẹ, đọc đủ bốn cảnh và tải một tệp PDF thật khớp bản vừa đọc.
- **Phân biệt hai hành trình** — tour 7 bước bắt đầu ở Dự án mới và kết thúc ở Lưu. Tour mẫu bắt đầu ở Chất liệu và kết thúc ở Đọc & xuất. Không thêm bước thứ tám, không yêu cầu tạo dự án thật để xem mẫu.

Lượt rà trước trên Chrome local với API mô phỏng đạt 67/67 kiểm tra tour, 4/4 ca trợ lý và bộ kiểm giao diện song ngữ. Sáu phát hiện sau đến từ lượt thử bổ sung. Các tiêu chí dưới đây là kỳ vọng sau sửa.

## A. Sáu vấn đề trong tour hiện tại

| Mã và mức ưu tiên | Tái hiện ở bản rà soát | Thay đổi dự kiến và điều kiện đạt |
|---|---|---|
| T1 · Cao · Viết & sửa | Dàn cảnh đủ tên và diễn tiến, chưa có kịch bản. Bước 6 mời chọn cảnh. Thực hành tới tiêu đề rồi mời sang Lưu. | Tách ba trạng thái ở bảng dưới. Phải nhìn thấy thao tác bắt đầu viết trước khi được mời chọn cảnh. Thực hành không tự tạo kịch bản. |
| T2 · Cao · Escape | Bước 6 → Thực hành → mở cảnh → Tập trung → Escape khi đang ở ô tiêu đề. Tour chuyển từ `waiting` sang `dismissed`. | Trình viết đánh dấu lần nhấn đã xử lý. Lần đầu chỉ thoát Tập trung, còn thanh tiến độ, tiêu điểm và nội dung. Lần sau mới áp dụng hành vi tour nếu không có lớp khác xử lý. Kiểm cả hộp thoại, phím khi đang ghép chữ và Escape khi chỉ có tour. |
| T3 · Cao · Quay lại | Từ một cảnh đang viết, mở tour, tới Làm rõ rồi đóng. Tải lại cùng thẻ vẫn ở Làm rõ. Thoát ngay bước 1 còn mở bộ chọn dự án. | Tách điều hướng xem trước khỏi vị trí làm việc. Đóng bằng ×, Escape hoặc Bỏ qua khi chỉ xem phải trả đúng màn, cảnh, vùng cuộn, con trỏ và trạng thái bộ chọn. Tải lại mở đúng màn gốc. Không làm mất sửa dở hoặc ghi đè tiến độ của dự án khác. |
| T4 · Vừa · Dàn cảnh | Ở bước 5, dự án đã có hai cảnh vẫn được mời chọn nguồn dù bộ chọn không còn hiện. | Dùng cùng quy tắc với trợ lý. Thực hành đưa tới điều khiển theo tình trạng danh sách cảnh. Không yêu cầu chọn lại nguồn của dàn cảnh đang dùng. |
| T5 · Vừa · Story plan | Bước 4 yêu cầu Lưu thay đổi trong khi trình sửa tự lưu và nút lưu tay nằm trong Tùy chọn bản lưu. | Với bản đang viết, dùng “Sửa từng mốc rồi chọn Xong để đóng ô sửa. FirstFrame tự lưu khi bạn dừng gõ. Chờ Đã lưu trước khi rời trang.” Khi lỗi, chỉ Thử lưu lại. Giữ Dùng khung này cho đề xuất đầu tiên và hướng dẫn lưu tay ở bước 7. |
| T6 · Vừa · Màn nhỏ | Ở 320 × 568 với mẫu Lá thư, bước 1, 2, 4, 6 mất vùng sáng. Với tài khoản trống, thẻ che nút Dự án mới. | Rút câu trùng, giới hạn chiều cao phần đọc và đặt thẻ sát mép. Ở 320 × 568 cỡ chữ mặc định, cả bốn bước phải thấy đích, không bị thẻ hoặc thanh ghim che. Nút Dự án mới thấy được trước và bấm được sau Thực hành. Giữ vùng lưu bước 7. |

### Đích của Thực hành

| Màn và trạng thái | Lời nhắc và đích đầu tiên |
|---|---|
| Dàn cảnh, chưa khởi tạo | Chỉ **Story plan nguồn** rồi nêu đúng tên nút bắt đầu theo trạng thái lưu. |
| Có dàn cảnh trống | **Tự thêm cảnh**. |
| Có cảnh thiếu tên hoặc diễn tiến | Chỉ cảnh thiếu đầu tiên, nêu trường cần điền trong **Nội dung**. |
| Đủ cảnh, chưa giữ nguồn để viết | **Lưu bản dàn cảnh để viết tiếp**. Nếu đã có bản nguồn, chỉ tới bước đối chiếu nguồn. |
| Viết & sửa, còn thiếu dàn cảnh | Giữ tiến độ 6/7. Dùng trợ lý chỉ phần thiếu và lối quay lại hiện có. |
| Viết & sửa, đủ cảnh nhưng chưa có kịch bản | Mở **Bắt đầu từ dàn cảnh nào?** để đối chiếu. Nêu **Bắt đầu viết từ bản dàn cảnh này**. Chờ tác giả tự bấm. |
| Đã có kịch bản | Giữ cảnh hiện tại, chỉ ô viết hoặc danh sách cảnh khi chưa chọn. Nêu **Lưu kịch bản**, **Đọc & xuất PDF** và **Chọn bản đã đọc & tải PDF**. |

**Cách làm.** Tách phần chọn đích dùng chung từ [guideRules.ts](../../../frontend/app/guideRules.ts) và [ContextualGuide.tsx](../../../frontend/app/ContextualGuide.tsx). [OnboardingTour.tsx](../../../frontend/app/OnboardingTour.tsx) dùng cùng dữ kiện cho lời nhắc, vùng sáng, tiêu điểm và thông báo thực hành. Ưu tiên lỗi, đang lưu hoặc điều khiển bị khóa. Khi thiếu đích, báo lý do và cho thử lại. Giữ Tiếp để xem trước, không coi việc xem là đã làm xong. Thao tác hướng dẫn chỉ mở vùng, cuộn và đặt tiêu điểm.

**Phân biệt xem và làm.** Ở bước 6 khi đã chọn Thực hành mà chưa có kịch bản, thanh tiến độ nhắc thao tác bắt đầu viết. Không mời sang Lưu ngay. Khi đã có kịch bản, chuyển lời nhắc sang chọn cảnh. Nếu người viết chỉ muốn xem tiếp, giữ lối **Xem bước Lưu** riêng. Kiểm cả khi tạo kịch bản thất bại, tải lại hoặc đổi dự án giữa chừng.

**Giữ vị trí.** Trong [WorkspaceTools.tsx](../../../frontend/app/WorkspaceTools.tsx) và [WorkspaceStage.tsx](../../../frontend/app/WorkspaceStage.tsx), phân biệt chuyển màn để xem tour với thao tác đổi bước của tác giả. Ghi nhớ vị trí soạn trước khi nút trợ giúp nhận tiêu điểm, theo dự án và phiên tour, chỉ trong bộ nhớ. Khi mở bằng bàn phím từ trợ giúp, trả tiêu điểm đúng nút mở nếu đó là điểm xuất phát. Không lưu văn bản vào tiến độ tour. Hủy khôi phục khi đổi dự án hoặc đích không còn hợp lệ. Nếu đã Thực hành hoặc Khám phá, lấy vị trí mới làm mốc. Hoàn tất 7/7 vẫn về trạng thái lưu. Thử cả trường hợp tải lại giữa tour và mở lại từ trạng thái tạm dừng.

## B. Tour tương tác Vải đầu mùa

### Điểm vào và cách ly

- Đặt lối thử cạnh **Bắt đầu hướng dẫn** ở trạng thái trống, trong **Hướng dẫn sử dụng** và trên [trang dự án mẫu](../../../frontend/app/sample/page.tsx). Giữ **Xem tour 7 bước**, **Tiếp tục hướng dẫn** và trang đọc nhanh `/sample` hiện tại.
- Từ Workspace mở `/sample/tour` trong thẻ mới theo mẫu `SampleProjectLink`, thông báo trước cho người dùng, dùng `rel="noopener"`. Giữ [AuthGate](../../../frontend/app/AuthGate.tsx) hiện hành. Trong tour luôn thấy **Dự án mẫu · Chỉ dùng trong thẻ này** và cách thoát về thẻ gốc. Khi vào trực tiếp có lối về Không gian viết, không tự tạo dự án.
- Dùng thành phần, tên bước và kiểu trình bày của [Workspace](../../../DESIGN.md). Mỗi màn có một thao tác chính, Trước, Thoát và tiến độ riêng. Nêu “Nội dung đã chuẩn bị sẵn. Bạn có thể thử mà không gọi AI.” Không giả lập thời gian chờ AI hoặc báo đã lưu lên máy chủ.
- Chỉ giữ mã bước, lựa chọn mẫu và mã phiên bản trong `sessionStorage` riêng, có phiên bản dữ liệu. Tải lại cho tiếp tục, bắt đầu lại có xác nhận nếu đã có lựa chọn. Dữ liệu hỏng thì về đầu, bị chặn lưu trữ thì dùng bộ nhớ và báo giới hạn. Không dùng khóa `firstframe:onboarding:v2`, khóa màn dự án, API dự án, hàng đợi lưu thật hay thông tin bản thảo.

<a id="sample-steps"></a>

### Hành trình sáu màn

| Màn | Người dùng làm gì | Kết quả nhìn thấy |
|---|---|---|
| 1 · Chất liệu | Chọn **Dùng ý tưởng mẫu**, đọc chuyện mẹ nhắc mùa vải, Huy đi mua và phải dắt xe về. Chọn **Cùng làm rõ ý tưởng**. | Thấy tên phim, chất liệu đã chọn và câu hỏi gợi mở. |
| 2 · Làm rõ | Với câu “Bạn muốn người xem nhận ra Huy quan tâm đến mẹ qua hành động nào?”, chọn chi tiết dắt xe hoặc để mở cho mẫu đề xuất. Chọn **Tạo khung truyện**. | Phân biệt chi tiết tác giả chọn và phần mẫu đề xuất. Giữ nhãn này khi xem lại nguồn. |
| 3 · Story plan | Xem tóm tắt, Mở đầu, Phần giữa, Kết thúc. Đối chiếu chi tiết ở bước 2. Chọn **Dùng khung này**. | Đề xuất trở thành bản đang dùng trong phiên mẫu. Có thể quay lại trước khi nhận. |
| 4 · Dàn cảnh | Chọn nguồn vừa nhận, bắt đầu dàn cảnh, xem bốn cảnh và mở cảnh bếp trưa. Chọn **Lưu bản dàn cảnh để viết tiếp**. | Thấy nhà buổi sáng → chợ → đường về → bếp buổi trưa, mục tiêu và hành động từng cảnh, bản nguồn đã giữ trong phiên. |
| 5 · Viết & sửa | Mở **Bắt đầu từ dàn cảnh nào?**, xác nhận bắt đầu, chọn cảnh 4. So sánh “Mẹ cảm ơn con đã đi mua vải.” với “Ngồi xuống ăn với mẹ đi.” bên cạnh động tác kéo ghế. Giữ câu đầu hoặc dùng câu sửa rồi chọn **Lưu kịch bản**. | Hai lựa chọn có bản đọc tương ứng. Cho quay lại đổi câu. Nêu lý do câu mời giúp người xem hiểu mẹ muốn Huy ở lại. |
| 6 · Đọc & xuất | Chọn bản đã lưu trong phiên, đọc cả bốn cảnh rồi bấm **Chọn bản đã đọc & tải PDF** sau toàn văn. | Tải PDF đúng câu thoại của mẹ, cho tải lại đúng bản, thử câu còn lại hoặc kết thúc. Có lối **Bắt đầu viết câu chuyện của tôi** về Workspace. |

**Ranh giới đề xuất cho bản đầu.** Cho người dùng trực tiếp chọn, nhận khung, giữ nguồn, đổi thoại, lưu trong phiên và tải tệp. Chỉ hai câu thoại mẫu được chọn để xuất. Nêu giới hạn trước khi sửa. Viết tự do thuộc dự án riêng. Không tự nhập mẫu vào thư viện. Giao diện và hướng dẫn có tiếng Việt, Anh. Kịch bản và PDF mẫu giữ tiếng Việt khi đổi giao diện.

### Một nguồn nội dung cho màn đọc và PDF

1. Dùng [sampleProject.ts](../../../frontend/app/sampleProject.ts) cho ý tưởng, thứ tự bốn cảnh và cảnh mở đầu buổi sáng. Tham khảo cảnh chợ, đường về trong [prototype](../../../frontend/app/prototype/page.tsx). Dùng `landingExample` và [README](../../../README.md) cho hành động và hai câu thoại cuối. Chuẩn hóa cảnh bếp trưa thành cảnh 4, tránh lặp số 1 của trích đoạn độc lập. Không sửa nội dung đang hiển thị trên trang chủ.
2. Tạo dữ liệu mẫu có kiểu, ID cảnh và khối ổn định. Kết xuất hai bản từ cùng dữ liệu, chỉ khác lời cuối của MẸ. Dùng [ScreenplayBlockText](../../../frontend/app/ScreenplayText.tsx) và phần đọc thuần của [SavedScript](../../../frontend/app/ScreenplayReading.tsx) khi phù hợp. Không nối vào thao tác chọn bản của dự án thật.
3. Đề xuất sinh trước hai PDF bằng [render_pdf](../../../backend/app/application/screenplay_pdf.py) từ cùng dữ liệu mẫu, đóng gói cùng frontend. Chỉ chứa văn bản mẫu công khai. Đặt tên tệp có phiên bản nội dung và mã câu thoại. Dùng bảng ánh xạ cố định từ bản đọc tới tệp. Không mở API tạo PDF tùy ý, không cần DB hoặc dịch vụ AI. Mỗi lần thay nội dung phải sinh và kiểm lại cả hai tệp.
4. Khi thay lựa chọn nguồn, yêu cầu xem lại phần phụ thuộc đã đổi. Khi thay thoại, đánh dấu cần lưu rồi đọc lại, giữ bản đã lưu trước đó. Chỉ hiện phiên bản đã lưu trong phiên. Nếu đổi bản khi đang tải, không gắn kết quả cũ cho bản mới. Chặn nhấn đúp, kiểm loại tệp và chữ ký PDF, cho thử lại khi tệp lỗi hoặc mạng ngắt. Chỉ báo đã gửi yêu cầu tải khi trình duyệt nhận tệp hợp lệ.

**Ca nghiệm thu xuyên suốt.** Từ màn chưa có dự án, mở tour, giữ bản đầu có câu cảm ơn và đọc toàn văn. Quay lại cảnh 4, dùng câu mời, lưu và tải bản sửa. Mở lại bản đầu để tải lần nữa. Hai PDF phải có cùng ba cảnh đầu, cùng động tác kéo ghế ở cảnh 4 và mỗi tệp chỉ có đúng một câu kết đã chọn. Quay lại thẻ gốc vẫn chưa có dự án. Lặp lại từ một cảnh đang sửa dở để kiểm tra bảo toàn nội dung.

## C. Thứ tự triển khai đề xuất ban đầu

Tất cả nhắm vào `dev`. Dự toán gồm mã, kiểm thử, tài liệu và tệp sinh. Tối đa 499 dòng thêm + xóa mỗi PR. Ghi riêng dung lượng PDF nhị phân. Khi triển khai mới tra issue trùng, chốt Refs/Closes, SHA và thân PR. Mỗi phần phụ thuộc bắt đầu sau khi phần trước đã vào dev và được kiểm lại.

| PR và nhánh dự kiến | Phạm vi và phụ thuộc | Kiểm đỏ trước sửa → xanh sau sửa | Dòng ước tính |
|---|---|---|---:|
| 1 · `fix/tour-practice-targets` | T1, T4, T5. Quy tắc chung, lời nhắc và đích. | Thử đủ trạng thái bảng A bằng trợ lý và tour. Sai nhãn hoặc tiêu điểm → cùng chỉ đúng thao tác. | 300–460 |
| 2 · `fix/tour-focus-escape` | T2. Độc lập với 1. | Một Escape đóng hai lớp → chỉ đóng lớp đang dùng, không mất tiến độ. | 80–160 |
| 3 · `fix/tour-return-to-writing` | T3, sau 1–2. | Rời cảnh, đổi màn đã nhớ → giữ vị trí, nội dung và hành vi khi đã Thực hành. | 260–430 |
| 4 · `fix/tour-mobile-targets` | T6, sau 1 và 3. | Đo đích trước khi bấm → có vùng sáng và không bị che, kể cả khi xoay. | 220–410 |
| 5 · `feat/lychee-tour-content` | Dữ liệu dùng chung và trạng thái phiên mẫu, độc lập với 1–4. | Thiếu hợp đồng bốn cảnh → đúng thứ tự, hai câu kết, chuyển bước và phục hồi phiên hợp lệ. | 200–360 |
| 6 · `feat/lychee-tour-pdf` | Sau 5. Bộ sinh, hai tệp và kiểm nội dung. | Thiếu tệp hoặc đảo hai bản → đối chiếu đúng từng khối, người nói và câu cuối. | 160–320 |
| 7 · `feat/lychee-tour-workflow` | Sau 5. Thành phần sáu màn và lựa chọn thoại, chưa công bố lối vào. | Kiểm chuyển bước, từ chối, quay lại, lưu từng bản và đọc. Không tự nhận thay người dùng. | 330–470 |
| 8 · `feat/lychee-tour-download` | Sau 6–7. Ghép trang thử, tải và thử lại. | Tải sai bản, lỗi tệp, đổi bản giữa chừng → chỉ giao đúng tệp và giữ bản đọc. | 210–370 |
| 9 · `feat/lychee-tour-entry` | Sau 1–4 và 8. Điểm vào, kiểm hai thẻ, CI, README và hướng dẫn chạy lại. | Từ tài khoản trống và dự án dở tới PDF, trở lại đúng chỗ. Kiểm đủ hai ngôn ngữ. | 200–380 |

## D. Kiểm chứng và điều kiện phát hành

- **Cách ly.** Dùng checkout sạch không nạp `.env` của repo, `PYTHON_DOTENV_DISABLED=1`, SQLite tạm và provider giả khi cần backend. Dùng fixture Lá thư và Vải đầu mùa. Không gọi AI thật. Thêm ca hồi quy trên đúng SHA trước sửa và chạy lại cùng kỳ vọng. Với khả năng mới, kiểm hành vi thiếu thay vì coi lỗi cài đặt là bằng chứng.
- **Lệnh dự kiến.** Từ `frontend/` chạy `pnpm typecheck && pnpm lint && pnpm test && pnpm build && git diff --check`. Trên bản dựng QA cục bộ với Playwright và `TOUR_TEST_URL`, chạy `node tests/onboarding-seven-steps.browser.cjs`, `node tests/contextual-guide.browser.cjs`, `node tests/ui-language.browser.cjs` và bản `--disabled` tương ứng. Thêm `node tests/sample-tour.browser.cjs` vào CI. Chạy `pnpm test:browser:screenplay-mobile` với fixture riêng. Từ `backend/` chạy `python -m pytest -q tests/test_screenplay_pdf.py tests/test_sample_tour_pdf.py` sau khi thêm bộ kiểm mẫu.
- **Tương tác.** Chrome 320 × 568, 390 × 844, 1440 × 900, xoay ngang, 320 × 260, chữ 200%, giảm chuyển động, chạm và chỉ dùng bàn phím. Kiểm Tab, Shift+Tab, Enter, Space, Escape, viền tiêu điểm và tương phản theo DESIGN.md. Ở màn cực thấp, ưu tiên cuộn đọc được, thấy nút thao tác và chỉ đúng đích khi Thực hành. Đo trước khi công cụ kiểm tự cuộn.
- **Hai thẻ.** Mở từ dự án có sửa dở và tour đang tạm dừng. So sánh nội dung, cảnh, con trỏ, trạng thái lưu, tiến độ và yêu cầu mạng với lượt đối chứng không mở mẫu. Phân biệt lượt tự lưu vốn có với yêu cầu do tour gây ra. Tab mẫu phát sinh 0 yêu cầu dự án và 0 lượt AI. Không ghi tiến độ tour thật. Thử tải lại, mở lại, từ chối lưu trữ, lỗi xác thực và thoát ở cả sáu màn.
- **PDF.** Bắt sự kiện tải thật bằng Playwright và đọc tệp tải về bằng `pypdf` như [test_screenplay_pdf.py](../../../backend/tests/test_screenplay_pdf.py). So tên phim, bốn tiêu đề, thứ tự hành động, người nói, dấu tiếng Việt và câu kết với toàn văn đang đọc. Kiểm cả hai bản, tải lại bản cũ sau khi chọn bản mới, mạng lỗi rồi thử lại. Không chấp nhận chỉ kiểm HTTP 200 hoặc đuôi tệp.
- **Nghiệm thu trải nghiệm đề xuất.** Nhờ 5 người chưa dùng FirstFrame tự tìm tour, thay lời mẹ, tải đúng PDF và trở về nơi xuất phát. Ghi bước bị kẹt và số lần cần trợ giúp. Mục tiêu ít nhất 4/5 hoàn thành không cần chỉ thêm, 0 bản tải sai. Báo riêng nếu chưa thử với người thật.
- **Dừng và khôi phục.** Dừng mở rộng nếu mất sửa dở, ghi dự án ngoài ý muốn, gọi AI từ mẫu, sai phiên bản PDF hoặc không thoát được. Gỡ lối vào và vô hiệu hóa trang tour mẫu nếu lỗi thuộc mẫu, giữ trang đọc nhanh và tour cũ. Nếu hồi quy ở Workspace, hoàn tác riêng PR gây lỗi theo quy trình repo. Không xóa tiến độ thật hoặc phục hồi đè dữ liệu. Chạy lại ca lỗi, hai thẻ và luồng xuất PDF dự án thật bằng fixture trước khi mở lại.

## E. Kết quả triển khai local

Đã làm phần 1–4 trước, sau đó phần 5–9 trong cùng cây làm việc theo yêu cầu chỉ làm local. Khi đồng bộ đầu lượt, `dev` và `origin/dev` cùng ở `ffd03d1e`, `main` và `origin/main` cùng ở `180612ad`. Các issue liên quan là #22 và #64. Chưa thay đổi issue hay tạo PR. Kết quả dưới đây áp dụng cho thay đổi chưa commit trên nền đó.

| Hạng mục | Bằng chứng kiểm tra local |
|---|---|
| T1–T6 | Trước sửa, 29 trong 33 ca con của bộ kiểm khi viết thất bại. Sau sửa, các ca cũ đạt ở 320, 390 và 1440 px. Bổ sung kiểm Escape khi ghép chữ, cảnh thiếu đầu tiên và lỗi tự lưu. |
| Tour cũ và trợ lý | 67/67 kiểm tra tour bảy bước và 4/4 ca trợ lý đạt. Bộ kiểm trình viết di động đạt 62/62 với SQLite tạm và provider giả. |
| Tour mẫu | Đi từ màn trống và từ cảnh sửa dở có lỗi lưu đến tải PDF. Kiểm tra thoát ở cả sáu màn, đổi lựa chọn, tải lại trang, xác nhận đặt lại, từ chối lưu trữ, bàn phím, chạm, xoay màn hình và cỡ chữ 200%. Không có yêu cầu dự án hoặc AI từ mẫu. |
| PDF | 14/14 kiểm tra Python đạt. Hai bản tải xuống khớp toàn văn bốn cảnh. Bộ sinh tái tạo đúng từng byte PDF và bảng mã toàn vẹn. Bản cảm ơn 41.397 byte, bản mời 41.406 byte. Kiểm tra khi tệp sai, mạng mất và đổi bản trong lúc tải. |
| Cấu hình | Typecheck, lint, 54 bộ kiểm frontend, production build và kiểm tra khoảng trắng đạt. Đã thử khi bật và tắt chuyển ngôn ngữ, đăng nhập Google với tài khoản mô phỏng, chặn truy cập khi chưa đăng nhập. |

Xem [hướng dẫn chạy lại](../../testing/new-user-tour.md). Chưa chạy CI từ xa, phát hành, thử trên điện thoại thật, dùng trình đọc màn hình thật hoặc tổ chức nghiệm thu với năm người mới.

## Bàn giao cho Mực sau phần đọc G2

- Giữ tour 7 bước và mẫu 6 màn độc lập. Mực dùng lại mô tả, đích, điều kiện hoàn thành và hành vi quay lại của từng bước. Chế độ xem có thể đi tiếp thủ công. Khi thực hành, tín hiệu thành công thực tế mới tự chuyển bước. Tách tín hiệu xem, làm mẫu, bỏ qua và hoàn thành.
- Trong [checklist cá nhân](../story-memory-continuity/plan.md#personal-checklist), tín hiệu **Xong** hoặc **Mở lại** chỉ thay đổi việc được chọn. **Có chủ ý** chỉ thay đổi cảnh báo tương ứng. Các thao tác này không tự hoàn thành bước tour. Tiến độ mẫu, lời nhắc và bản minh họa không ghi vào danh sách thật hoặc hàng chờ duyệt. Kiểm K1a và U5.
- Không đưa bản thảo vào thẻ mẫu. Mẫu không ghi tiến độ thành thạo của dự án, không thêm dữ liệu học cho G7, không tạo tác vụ AI. Đóng Mực không mất khả năng mở hai hành trình.
- Trước G8a, kiểm trên cùng SHA các thay đổi giao nhau ở `ScreenplayEditor` và `checks.yml`. Giữ cả bộ kiểm tour và nhập PDF. Thử Escape, vùng sáng, điều hướng bằng phím, khôi phục nháp và tải đúng PDF khi bật hoặc tắt Mực.
- Ghi kết quả tour nền riêng với [U1–U6](../feature-film-screenwriting/acceptance.md#tour-tests). T1–T6 trong tài liệu này là mã phát hiện tour, tách khỏi T1–T12 của Master Plan. G8b dùng từng đích đã đạt điều kiện riêng. Kiểm [U5a và U5b](../muc-adaptive-guidance/plan.md#u5-critic) trên góp ý Story Plan, tách khỏi tour mẫu. U5a giữ nháp ngoài nguồn khi quay lại. U5b dừng chỉ dẫn ngay khi nháp đổi nguồn. Mực không ghi thêm hoặc thay đổi lịch tự lưu. Phản hồi tự lưu không hoàn thành bước ngoài điều kiện của tour. Xem nguồn không tính là đã sửa hay hoàn tất bước. Khi G4b tắt, tour và điều hướng trực tiếp vẫn hoạt động. G8c chỉ thử sau khi có bằng chứng về nhu cầu nhắc.

Áp dụng [bảng tín hiệu 7 bước](../muc-adaptive-guidance/plan.md#tour-events) cho tour dự án thật. Bước 6 chỉ ghi nhận thao tác sửa, bước 7 xác minh đã lưu đúng bản. Chạy U2 với cả chế độ xem và thực hành, bao gồm tự lưu trả về sớm.

**Mẫu Vải đầu mùa** — Tách tín hiệu theo thẻ và phiên mẫu. Dùng [sáu màn](#sample-steps) làm căn cứ. Lần lượt kiểm đã dùng ý tưởng và chọn làm rõ, đã chốt lựa chọn kể cả để mở có chủ đích, đã nhận khung, đã giữ dàn cảnh, đã chọn và lưu bản thoại mẫu, đã nhận đúng PDF của bản vừa đọc. Hủy tải, lỗi tệp hoặc đổi bản khi đang tải đều chưa hoàn tất. Không phát tín hiệu lưu dự án thật.

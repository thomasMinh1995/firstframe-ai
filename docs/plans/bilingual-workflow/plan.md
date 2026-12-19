# Firstframe song ngữ Việt – Anh

**Kế hoạch triển khai hai giai đoạn · 18/12/2026 · Giai đoạn 1 hoàn tất ở [#578](https://github.com/thomasMinh1995/firstframe-ai/pull/578) · Giai đoạn 2 từ #580**

Tác giả có thể dùng giao diện tiếng Việt để viết một phim tiếng Anh, hoặc dùng giao diện tiếng Anh để viết một phim tiếng Việt. Đổi giao diện giữa lúc viết chỉ thay cách ứng dụng giao tiếp với tác giả. Đổi ngôn ngữ sáng tác xác định tiếng dùng cho phần AI tạo mới.

| Mốc | Kết quả có thể kiểm tra | Tài liệu thực hiện | Ngày công dự kiến |
| --- | --- | --- | ---: |
| 1A · Nền tảng | Đổi giao diện tại chỗ, kể cả lúc lưu hoặc AI đang chạy. Lỗi và tiến trình dùng ngôn ngữ giao diện. | [Giai đoạn 1, PR 01–05](giai-doan-1.md) | 4–6 |
| 1B · Luồng tác giả | Từ trang chủ, đăng nhập, trợ lý, sáu bước viết đến thư viện và tải PDF đều có nhãn Việt và Anh. | [PR 06–23](giai-doan-1.md) | 13–19 |
| 1C · Phủ giao diện | Hoàn tất công cụ nội bộ, kiểm bản dịch và nghiệm thu giao diện trước khi bật rộng. | [PR 24–27](giai-doan-1.md) | 3–5 |
| 2A · Ngôn ngữ của từng lượt | Chọn tiếng sáng tác cho lượt mới, thấy tiếng sắp dùng, giữ đúng phiên bản cũ và lượt đang chạy. | [Giai đoạn 2, PR 28–33](giai-doan-2.md) | 5–8 |
| 2B · Chất lượng AI | Làm rõ, khung truyện, dàn cảnh, viết, sửa và góp ý theo tiếng đã chốt, giữ tên, trích dẫn và ý đồ. | [PR 34–40](giai-doan-2.md) | 10–18 |
| 2C · Xuất và nghiệm thu | PDF mới có nhãn đúng, PDF đã chọn giữ nguyên. Đối chiếu từng hướng ngôn ngữ và từng mô hình trước phát hành. | [PR 41–44](giai-doan-2.md) và [sửa công cụ đo](pr-45-body.md) | 5–9 |

**Phạm vi.** Tác giả có thể soạn, lưu và xuất nội dung chủ ý dùng cả hai tiếng trong một kịch bản. Dịch toàn bộ bản đã lưu, duy trì hai bản dịch tương ứng từng cảnh, PDF hai cột, tiếng thứ ba và tuỳ chọn riêng cho ngôn ngữ góp ý nằm ngoài đợt này. Mọi quyết định mặc định và ngưỡng chất lượng dưới đây là đề xuất để triển khai.

**Kết quả trên dev.** Đã kiểm hai lựa chọn độc lập, lịch sử và PDF. [Đánh giá Qwen 2.5 3B](../../evaluations/writing-language/README.md) chưa đạt ngưỡng G2. Giữ thử nghiệm AI tắt theo mặc định. Xem [cách thử và quay lui](../../setup/bilingual-writing.md).

## 1. Hai lựa chọn của tác giả

| Đặc điểm | Ngôn ngữ giao diện · Interface language | Ngôn ngữ sáng tác · Writing language |
| --- | --- | --- |
| Giá trị | Tiếng Việt / English | Tự nhận diện / Tiếng Việt / Tiếng Anh |
| Ban đầu | Tiếng Việt, giữ trải nghiệm hiện tại. Lần sau đọc lựa chọn hợp lệ trên trình duyệt. | `auto` cho dự án mới. Dự án cũ dùng lựa chọn đã lưu. |
| Vị trí | Đầu trang chủ và đăng nhập, thanh đầu trang trong ứng dụng. Có tên truy cập đầy đủ trên màn hẹp. | Chất liệu, ngay trước thao tác làm rõ. Hiện tiếng sắp dùng bên cạnh thao tác AI khi nguồn khác tiếng hoặc cần chọn lại. |
| Lưu ở đâu | Lưu `uiLanguage` trên trình duyệt bằng cookie `ff_ui_language` chỉ chứa `vi` hoặc `en`. | Giữ `Project.response_language` và API `auto`, `vi`, `en`. Lưu theo dự án qua cơ chế tự lưu hiện có. |
| Tác động | Nút, hướng dẫn, trợ lý theo quy tắc, tiến trình, lỗi, ngày giờ, trợ năng, mẫu tĩnh do Firstframe biên soạn. | Câu hỏi AI, tóm tắt, khung truyện, gợi ý dàn cảnh, hành động, thoại mới, nhận xét và ví dụ sửa, nhãn trong bản xuất mới. |
| Không đổi | Dự án, nội dung, ngôn ngữ sáng tác, lượt AI, nguồn, phiên bản, bản xuất. | Giao diện, các dự án khác, văn bản đã viết, câu trả lời, kết quả cũ, tệp đã chốt. |

**Ví dụ.** Người viết chọn English cho giao diện và Tiếng Việt cho dự án. Nút hiện **Create story plan**, AI viết khung truyện bằng tiếng Việt. Đổi giao diện thành Tiếng Việt khi đang chạy thì nút thành **Tạo khung truyện**, vẫn một lượt, đúng bản đang đọc. Khi người viết chuyển sáng tác sang tiếng Anh rồi lưu, nút vẫn là **Tạo khung truyện**. Lần chủ động yêu cầu tiếp theo dùng tiếng Anh.

### Cách diễn đạt trên màn hình

Giữ **Story plan** ở cả hai giao diện theo [quy ước đặt tên hiện tại](../../../DESIGN.md). Dùng **khung truyện** trong câu và tên thao tác tiếng Việt. Đặt bộ chọn giao diện trên đầu trang để tác giả đổi tiếng ngay khi gặp hướng dẫn khó hiểu mà không cần rời cảnh đang sửa.

| Thành phần | Tiếng Việt | English |
| --- | --- | --- |
| Điều hướng | Chất liệu → Làm rõ → Story plan → Dàn cảnh → Viết & sửa → Đọc & xuất | Story idea → Clarify → Story plan → Scene outline → Write & revise → Read & export |
| Nhắc cạnh lựa chọn | AI sẽ dùng ngôn ngữ này cho nội dung mới. Bản đang viết được giữ nguyên. | AI will use this language for new content. Your existing draft stays as written. |
| Ý tưởng chưa rõ tiếng | Chọn ngôn ngữ sáng tác rồi thử lại. | Choose a writing language, then try again. |
| Khác nguồn cũ | Dàn cảnh gốc bằng tiếng Việt. Lần viết tiếp theo dùng tiếng Anh. | The original outline is in Vietnamese. The next draft will be in English. |
| Lỗi đầu ra | AI đã trả lời sai ngôn ngữ. Bản đang viết vẫn được giữ. | AI replied in the wrong language. Your draft is unchanged. |
| Phân biệt hai loại góp ý | Hướng dẫn sử dụng / Góp ý kịch bản | App help / Screenplay feedback |

Khi chỉ biết tiếng đã **yêu cầu**, dùng mẫu “Khi lập dàn cảnh, bạn đã chọn tiếng Việt. Lần viết tiếp theo dùng tiếng Anh.” Chỉ khẳng định ngôn ngữ thực tế khi có căn cứ. Tên người nói, lời trích, tựa phim do tác giả đặt, tình tiết và ý đồ không phải nhãn giao diện. Những bản cũ không rõ tiếng vẫn đọc và sửa được.

## 2. Điểm xuất phát đã kiểm tra

Nền lập kế hoạch là [dev tại e4187829c2fea9c6d5f6162dd32c66195cb7ef18](https://github.com/thomasMinh1995/firstframe-ai/commit/e4187829c2fea9c6d5f6162dd32c66195cb7ef18), khớp GitHub lúc lập kế hoạch. Không dùng dữ liệu từ dự án thật.

- [Kiểu ngôn ngữ](../../../frontend/app/language.ts) đã tách `UiLanguage` và `ResponseLanguage`. [Layout](../../../frontend/app/layout.tsx) cố định `lang="vi"`. [Workspace](../../../frontend/app/Workspace.tsx) vẫn ép nhãn góp ý sang Việt và đưa `response_language` vào [tiến trình](../../../frontend/app/progressState.ts). Trong 52 tệp TSX có 48 tệp chứa chữ có dấu tiếng Việt. Con số này bao gồm mẫu và nội dung, chỉ dùng để ước lượng công rà soát.
- [Tự lưu](../../../frontend/app/projectAutosave.ts) nhận biết một lỗi theo tiền tố “Thời lượng · ”. [API](../../../frontend/app/projectsApi.ts) nhận cả lỗi HTTP, sự kiện NDJSON và bản khung truyện tạm. [Trợ lý](../../../frontend/app/guideRules.ts), tour và [tên bước](../../../frontend/app/workspaceToolState.ts) có nhiều câu dùng lại trong hành động.
- [Bộ chọn ngôn ngữ](../../../backend/app/application/language.py) đã ưu tiên lựa chọn tay và có thể trả lỗi khi chưa chắc. [Khung truyện](../../../backend/app/application/workflow.py) đọc thiết lập dự án, còn [gợi ý cảnh](../../../backend/app/application/scene_suggestions.py), [viết](../../../backend/app/application/screenplay_writing.py) và [góp ý cảnh](../../../backend/app/application/screenplay_review.py) thường đọc ngôn ngữ trong dàn cảnh gốc. Đổi lựa chọn sau khi lập dàn cảnh có thể cho hai kết quả khác nhau.
- [Xuất PDF](../../../backend/app/application/screenplay_pdf.py) hiện chỉ dùng “Target duration” khi nguồn chọn rõ `en`. Nguồn tự nhận diện ra tiếng Anh vẫn có thể in nhãn Việt. [Trình đọc](../../../frontend/app/ScreenplayReading.tsx) tái sử dụng bản đã chọn theo kịch bản và ảnh.
- Thử cục bộ ngày 17/12 với Qwen 2.5 3B và [Vải đầu mùa](../../../README.md). Cùng chọn tiếng Anh, bản nguồn Việt cho *mulberries*, rồi *Summer Ripe Apples*, cuối cùng viết cảnh tiếng Việt. Bản nguồn Anh cho *First Lychees* nhưng lặp hành động đặt vải và để mẹ gọi con “Mother”. Hai lần góp ý khung truyện báo `critic_status=failed`. Đây là hai ca hồi quy cần tái hiện. Chưa biết nguyên nhân lỗi góp ý hay tỷ lệ lỗi trên mô hình khác.

## 3. Cách tách trong mã và dữ liệu

### Giao diện

1. Đặt `UiLanguageProvider` phía ngoài `AuthGate`. Đề xuất đọc cookie hợp lệ tại layout phía máy chủ, truyền cùng giá trị ban đầu cho giao diện, `html.lang` và mô tả trang. Không suy từ địa chỉ IP, tài khoản, ý tưởng hoặc ngôn ngữ sáng tác. Không dùng biến toàn cục thay đổi giữa yêu cầu. Kiểm trang bị ảnh hưởng bởi kết xuất theo yêu cầu và bộ nhớ đệm trước phát hành.
2. Đổi tại chỗ bằng trạng thái React. Cập nhật `document.documentElement.lang`, tiêu đề và cookie cùng thao tác. Cookie áp dụng cho đường dẫn gốc, không đặt domain rộng. Nếu không lưu được, giữ lựa chọn trong thẻ hiện tại và báo ngắn. Thẻ khác nhận lựa chọn ở lần tải kế tiếp. Không dùng đổi URL, tải lại, thay `key` của cây soạn thảo hay tạo lại phiên đăng nhập.
3. Tách từ điển Việt và Anh theo tính năng với cùng kiểu khoá, kiểm tham số và số nhiều. Tận dụng `progressCopy`, `storyLabels` và `StoryResultCards`. Hàm ngoài React trả mã và đối số hoặc nhận từ điển tường minh. Kết xuất lại cả thông báo đang có. Dùng `Intl` cho số và thời gian theo `vi-VN` / `en-US`, giữ mốc giờ và múi giờ hiện hành. Chưa cần thêm thư viện.
4. Giữ ID trường, ID bước, khoá lưu tour, trạng thái, mốc trích dẫn, tiêu đề kỹ thuật `Beginning/Middle/Ending` và offset gốc độc lập với bản dịch. Tách cách hiển thị khỏi giá trị lưu. Ngôn ngữ giao diện không tham gia JSON dự án, prompt, khoá nội dung, nhận diện nguồn, điều kiện nhận đề xuất hoặc tạo PDF.
5. [Lỗi HTTP và stream](../../../backend/app/api/routes/projects.py) bổ sung mã ổn định và tham số giới hạn, giữ `detail` cũ, mã HTTP, header và cấu trúc `detail.run` khi có. Giao diện chọn lời giải thích theo mã, sau đó theo loại thao tác và trạng thái HTTP. Giữ `response_language_required`, `active_draft_run`, lỗi phiên, xung đột, giới hạn, lỗi nhà cung cấp và thử lại riêng biệt. Không dịch bằng so khớp câu hay đưa lỗi thô của mô hình ra màn hình.
6. Với nhãn có thể trở thành dữ liệu như tên dự án mặc định, “Cảnh mới” và dòng thời lượng, kiểm nơi ghi dữ liệu trước khi dịch. Dùng placeholder cho ô rỗng nếu hợp đồng cho phép. Giá trị kỹ thuật cũ giữ nguyên. Với tên bắt buộc, chỉ thay nhãn khi nhận diện được mặc định do hệ thống tạo, không suy từ một chuỗi người dùng có thể tự đặt. Parser tiếp tục hiểu cả hai dạng thời lượng.

### Sáng tác

| Dữ liệu đề xuất | Nguồn quyết định | Bất biến |
| --- | --- | --- |
| `response_language` | Lựa chọn của dự án hoặc yêu cầu `/api/generate` | Giữ nguyên tên trường API. `auto` là chế độ nhận diện. Yêu cầu cập nhật thiếu trường này phải giữ lựa chọn đã lưu. |
| `target_language` | Máy chủ chốt `vi` hoặc `en` khi bắt đầu lượt AI | Chỉ đọc trên kết quả mới, dùng lại khi tiếp tục. Không nhận giá trị giả mạo từ phần chỉnh văn bản. |
| `writing_language` của phiên bản kịch bản | Tiếng mục tiêu khi tạo hoặc nhận nội dung mới cho phiên bản đó | Dữ liệu phụ tuỳ chọn, không gắn nhãn cho từng câu, không đổi khi chỉ chuyển giao diện hoặc lựa chọn dự án. |
| `document_language` trên bản chọn PDF mới | Tiếng của phiên bản đang đọc | Cố định khi chọn. PDF cũ thiếu trường dùng quy tắc in cũ để giữ kết quả. |

Các tên trường mới là đề xuất. Chỉ thêm vào đối tượng cần tái hiện kết quả, không tạo thêm một thiết lập có quyền ghi. Dùng trường JSON tuỳ chọn, bỏ qua khi thiếu để các bản cũ không đổi dạng tuần tự. Không chạy chuyển đổi hàng loạt hay ghi lại chỉ vì đọc.

- **Thứ tự chọn.** Tiếp tục hoặc phát lại lượt cũ dùng đích đã chốt. Lượt tương tác mới dùng lựa chọn hiện tại đã lưu của dự án, kể cả khi viết từ dàn cảnh cũ. `auto` xác định từ ý tưởng gắn với nguồn thao tác, không dựa vào nhãn, câu lệnh bổ sung, văn bản mẫu hoặc đầu ra AI. Nếu không đủ bằng chứng thì trả lỗi chọn tay trước khi gửi mô hình. `/api/generate` dùng chính ý tưởng và lựa chọn trong yêu cầu.
- **Đổi giữa chừng.** Cho đổi tiếng sáng tác qua tự lưu, so sánh `revision` và chờ xác nhận trước lượt mới. Giữ cảnh báo khi bản nguồn thay đổi. Nếu khác mục tiêu của bản cũ, nêu rõ tiếng sắp dùng cạnh hành động và cho quay về Chất liệu. Chỉ bắt đầu khi tác giả yêu cầu. Giữ nguyên câu hỏi, câu trả lời, trích dẫn, dàn cảnh, bản đã nhận và PDF. Đánh dấu góp ý hoặc phương án cũ hết hiệu lực theo `content_key`. Đổi riêng tiếng không buộc viết lại toàn bộ dàn cảnh.
- **Không gán ngược nguồn.** Lượt mới được phép có `target_language` khác `source.response_language`. Không thay đối tượng nguồn để ép prompt. Kết quả muộn gắn với đúng lượt, phiên bản, cảnh và phạm vi. Xem trước và nhận đề xuất vẫn kiểm lại nguồn. Chặn nhận nếu bản nền đổi, giữ khả năng đọc lịch sử và sửa tay.
- **Tạo nháp tự động.** Chốt lúc tạo nháp từ ý tưởng đã lưu, dùng suốt từng bước trong bản nháp. Giữ kiểm tra `source_key`, `candidate_revision`, cấu hình và khoá phát lại. Đổi thiết lập dự án không chuyển tiếng của lượt cũ. Tiếp tục từ bước chưa gửi khi đủ điều kiện. Không gửi lại khi chưa rõ kết quả, không tự đổi mô hình.
- **Bản xuất.** Chốt tiếng ở phiên bản kịch bản mới hoặc lần nhận thay đổi văn bản thực sự, kể cả sửa thủ công. Không thay văn bản đã nhập. Theo thứ tự ưu tiên khi chọn bản mới, lấy tiếng của phiên bản, rồi tiếng đã chốt của nguồn, rồi lựa chọn rõ hoặc nhận diện ý tưởng nguồn. Nếu vẫn chưa rõ, dùng quy tắc cũ, cho xuất thủ công. Ghi vào bản chọn, đối chiếu cả ảnh, tránh tái sử dụng nhầm PDF khác nhãn. Tải lại theo đúng ID.

## 4. Trình tự, công sức và phát hành

- Làm nền tảng trước, chuyển từng màn theo hành trình tác giả, sau đó kiểm cả luồng. Bật tiếng Anh có kiểm soát trong môi trường thử trước khi mở bộ chọn. Giai đoạn 1 chỉ cam kết giao diện. Trước khi hoàn thành giai đoạn 2, phần trợ giúp vẫn giải thích giới hạn của dàn cảnh cũ.
- Ưu tiên đo kết quả AI hiện tại trước lần thay đổi prompt đầu tiên. Tách lỗi chọn sai tiếng, sai nghĩa, sai cấu trúc, mất căn cứ và lỗi nhà cung cấp. Không coi mô hình trả đúng JSON là bằng chứng nội dung đúng.
- Dự toán cho một người làm lần lượt, 5 ngày mỗi tuần, tính cả viết kiểm thử và tự rà soát. Giai đoạn 1 khoảng **4–6 tuần**, giai đoạn 2 khoảng **4–7 tuần**. Chưa cộng thời gian chờ duyệt, chờ hạ tầng và các vòng cải thiện mô hình nếu không đạt. Hiệu chỉnh sau PR 05 và sau khi đo ở PR 29. Có thể phát hành giao diện trước khi xác nhận chất lượng AI song ngữ.
- Dừng phát hành nếu mất bản đang sửa, phát sinh lần gọi ngoài ý muốn, đổi giao diện làm thay đổi nội dung hoặc xuất sai phiên bản. Khi cần quay lui, tắt bộ chọn theo cấu hình phát hành và giữ lựa chọn đã lưu. Với AI, dùng lại phiên bản dịch vụ và bộ prompt đã kiểm tương thích, cho đọc và xuất các bản đã lưu. Không hạ phiên bản ghi nếu có thể làm mất trường mới.
- Chỉ ghi số liệu tổng hợp về ngôn ngữ, bước, mã lỗi, phiên bản prompt, mô hình và thời gian. Không gửi ý tưởng, kịch bản, lời thoại hoặc tên tài khoản vào sự kiện đổi tiếng. Giai đoạn 1 không cần dịch vụ dịch hoặc thêm phí AI.

## 5. Quy trình từng PR

Nền lập kế hoạch nêu trên áp dụng cho cả hai bảng. Khi bắt đầu triển khai, đồng bộ và ghi SHA `origin/dev` mới vào đúng mẫu. Tạo nhánh từ nền đó, đợi PR phụ thuộc được squash vào `dev` rồi cập nhật lại nền. Bảng ghi phụ thuộc kỹ thuật tối thiểu. Thứ tự số là cách triển khai mặc định để giảm xung đột ở Workspace và schema.

Các issue liên quan trên GitHub gồm [#14](https://github.com/thomasMinh1995/firstframe-ai/issues/14) về tiếng góp ý, [#15](https://github.com/thomasMinh1995/firstframe-ai/issues/15) về nhận diện và nhãn, [#252](https://github.com/thomasMinh1995/firstframe-ai/issues/252) về quay về ô chọn, [#22](https://github.com/thomasMinh1995/firstframe-ai/issues/22) về tour. Dùng những tình huống này để kiểm thử hồi quy. Mỗi dòng ở bảng thực hiện là phạm vi một issue dự kiến. Khi triển khai mới tìm lại theo phạm vi, dùng issue trùng hoặc tạo issue phù hợp và điền `Closes #___`. Tra số issue trong từng mẫu khi bắt đầu triển khai.

**Giới hạn 499 dòng thêm và xoá cộng lại mỗi PR**, kể cả kiểm thử, tài liệu, tệp sinh và lockfile. Các mức trong bảng đã chừa chỗ cho kiểm thử. Nếu vượt thì tách theo màn hoặc ranh giới xử lý và bổ sung mẫu trước khi mở PR. Không gộp dòng để đạt giới hạn. Mẫu đi cùng từng phần, không đưa toàn bộ thư mục kế hoạch vào một PR.

1. Dùng checkout cách ly, không nạp hay sao chép `.env`. Đặt `PYTHON_DOTENV_DISABLED=1`, `AUTH_MODE=local`, chỉ dùng SQLite và thư mục dữ liệu tạm đã kiểm tra đường dẫn. Dùng provider giả cho CI. Chạy mô hình thật và ghi chi phí riêng ngoài CI thường lệ.
2. Trước khi sửa chạy ca mới trên SHA nền. Ghi lỗi đúng hành vi rồi chạy lại cùng kỳ vọng sau khi sửa. Nếu đã xanh, ghi kết quả thật và bổ sung ca phân biệt. PR chỉ sửa tài liệu ghi RED/GREEN không áp dụng, kiểm liên kết và nội dung.
3. Theo [Checks](../../../.github/workflows/checks.yml), cài bằng `npm ci` trong frontend theo `package-lock.json`. Chạy `pnpm typecheck && pnpm lint && pnpm test && pnpm build && git diff --check`. Backend chạy `python -m pytest -q` trong `backend/` cùng bộ đích. Tên ca bổ sung ở mỗi mẫu là đề xuất, tạo trước khi chạy.
4. Nếu tác động giao diện, kiểm màn liên quan ở 320, 390 và 1440 px bằng chuột, chạm và chỉ bàn phím. Kiểm focus, đọc màn hình, giảm chuyển động, tương phản và không tràn ngang. Luồng kịch bản chạy `pnpm test:browser:screenplay-mobile` với [fixture](../../../backend/tests/ui_workspace_fixture.py) theo [workflow mobile](../../../.github/workflows/screenplay-mobile.yml).
5. Từ gốc repo kiểm `git diff --check origin/dev...HEAD` và `git diff --numstat origin/dev...HEAD`, đối chiếu tổng trên GitHub. Mở PR nháp vào `dev` theo mẫu, rà toàn diff và ý kiến review, theo dõi mọi kiểm tra áp dụng trên SHA cuối. Việc phát hành và hợp nhất chỉ thực hiện khi nằm trong phạm vi được giao.

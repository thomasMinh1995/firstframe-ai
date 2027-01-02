# FirstFrame · G2–G4 · Phiên bản, checklist, Story Memory và ảnh hưởng

**Trạng thái** — Kế hoạch thuộc [Master Plan FirstFrame × Mực](../feature-film-screenwriting/plan.md). Mốc 31/12/2026, [dev a28ed08c](https://github.com/thomasMinh1995/firstframe-ai/commit/a28ed08c4f4a4ab9110e8fcb08dfc9e52bd24241). Chưa triển khai các phần đề xuất. Xác minh lại SHA khi bắt đầu từng phần.

**Sau #1019** · G0 còn chờ [nối nháp cùng v7](../verify-story-to-pdf-p0/next-p0.md#g0-v7-cross-sha) và lô 4+2. G2 trên TXT/Fountain vẫn chờ G0 và A1–A9. PDF dài cần G1 và hồi quy trên bản đã tích hợp, theo [phiếu PDF](../import-screenplay-pdf/checklist.md#g1-p41-p43).

**Thứ tự G2** — G0 và A1–A9 của #874 → so bản → đọc ý đồ → tìm liên hệ trực tiếp → checklist chỉ đọc → lưu việc cá nhân ở P1. Phần ghi việc độc lập với G3, không chờ Character Bible hay bằng chứng tìm chữ bỏ sót. Giữ bốn PR nền, kiểm được khi tắt AI. Với TXT/Fountain, G2 độc lập với [#894](https://github.com/thomasMinh1995/firstframe-ai/issues/894). Không chờ P27 hoặc P28 để mở G2 trên TXT/Fountain.

**Riêng PDF dài** — P01–P24 đã tích hợp. [P23](../import-screenplay-pdf/p19-p28.md#p23-results) đạt 6/6 mẫu ngắn. [P26](../import-screenplay-pdf/p19-p28.md#p26-results) và [P25](../import-screenplay-pdf/p19-p28.md#p25-results) đã tích hợp. [P27 #923](https://github.com/thomasMinh1995/firstframe-ai/pull/923) đã tích hợp. Đã mở lại ba dự án cũ. [#926](https://github.com/thomasMinh1995/firstframe-ai/pull/926) đã vào dev. P29 đạt 4/4 mẫu tại máy, P30 đã kiểm tại máy. P31 [#930](https://github.com/thomasMinh1995/firstframe-ai/pull/930) đã qua staging. P32 ([#932](https://github.com/thomasMinh1995/firstframe-ai/pull/932)) đã vào [dev cdb03310](https://github.com/thomasMinh1995/firstframe-ai/commit/cdb033107b21cbccf2e0ec253fc9964b39dc8d5d). Đã tích hợp P33 và P34. Kết quả A–E chỉ dùng hồi quy. G1 còn chờ PDF1–PDF6, kiểm an toàn P32, hồi quy P33–P34 và P35–P38 cùng [P29–P31](../import-screenplay-pdf/p29-p31.md), kiểm toàn trình trên cùng SHA staging có P38 (#977) và bổ sung bằng chứng độc lập. Số trang và mã lề chỉ lưu nguồn không phải ý đồ do tác giả xác nhận. Theo [lộ trình P19–P28](../import-screenplay-pdf/p19-p28.md), chờ [G1 đạt sau kiểm lại](../feature-film-screenwriting/acceptance.md#g1-after-merge) rồi kiểm lại C1–C6, M1–M4, I1–I4, K1–K2 trên dự án v2. Đối chiếu chữ, mã cảnh, người nói và thứ tự khi đổi giao diện VI/EN. P28 không phải điều kiện nghiệm thu G2 và không cấp quyền gọi AI.

| Thứ tự | Câu hỏi của tác giả | Đầu ra nhỏ nhất dùng được |
|---|---|---|
| 1 · Screenplay Version Comparison | Từ bản tôi nhập đến bản hiện tại, những câu nào đã đổi? | Xem thay đổi so với bản trước ngay khi mở, hoặc chọn v1 đã duyệt làm mốc. |
| 2 · Story Memory | Khi viết bản này, tôi đã muốn giữ điều gì và còn để ngỏ điều gì? | Xem lại lựa chọn có nguồn của đúng phiên bản và biết cần quay về đâu để sửa. |
| 3 · Impact Analysis | Sau thay đổi này, tôi nên đọc lại chỗ nào? | Từ một thay đổi cụ thể, mở từng đoạn liên quan và xem lý do được gợi ý. |

## 0. Điều kiện bắt đầu

**Điều kiện G0 sau #1010** · [#953](../verify-story-to-pdf-p0/pr-14-body.md) đã xử lý nguồn trong đề xuất. [Ca 06 sau #962](../verify-story-to-pdf-p0/pr-15-body.md) dừng trước khi gửi `outline_cut_review`, chưa đến Writer và PDF. [Kiểm Critic sau #971 và #972](../verify-story-to-pdf-p0/next-p0.md#g0-critic-971-972) trước khi kết luận #356. Khi chọn SHA G0, đối chiếu [bộ prompt](../verify-story-to-pdf-p0/next-p0.md#g0-scene-craft), [ba chính sách theo phiên bản](../verify-story-to-pdf-p0/next-p0.md#g0-repair-975), [điều kiện v3 → v4](../verify-story-to-pdf-p0/next-p0.md#g0-repair-995), [v4 → v5 và Writer v55](../verify-story-to-pdf-p0/next-p0.md#g0-repair-1003), [v5 ↔ v6 ↔ v7 theo SHA](../verify-story-to-pdf-p0/next-p0.md#g0-versions) và [bằng chứng hai cờ tắt](../verify-story-to-pdf-p0/next-p0.md#g0-backend-flags). Riêng PDF dài cần kiểm [P35–P38](../import-screenplay-pdf/checklist.md#g1-regression) trong hai lượt G1. Giữ G2 trên TXT/Fountain độc lập với G1.

- [ ] **Nhập văn bản** — [#874](https://github.com/thomasMinh1995/firstframe-ai/issues/874) đã đóng. [P27 đã kiểm trên bản sao](https://github.com/thomasMinh1995/firstframe-ai/blob/9feca6dc06e563d7e65327a0abdc911cc18b3c1a/docs/plans/import-screenplay-pdf/p27.md#L69). Đối chiếu [bằng chứng cục bộ A1–A9](../import-screenplay/acceptance.md) với SHA nghiệm thu. Sau nhập TXT/Fountain, sửa thoại, tự lưu và tải lại vẫn đọc được v1 đã duyệt, khôi phục và xuất đúng bản. Tách tệp gốc, v1 đã duyệt và bản đang viết.
- [ ] **P0 hiện tại** — Đối chiếu các việc chặn nghiệm thu trong [kế hoạch từ ý tưởng đến PDF](../verify-story-to-pdf-p0/plan.md) và [kết quả kiểm ngoại tuyến](../verify-story-to-pdf-p0/offline-p0.md). Kiểm lại [#725](https://github.com/thomasMinh1995/firstframe-ai/issues/725) về hành động trước Writer, [#356](https://github.com/thomasMinh1995/firstframe-ai/issues/356) về góp ý đúng nguồn và kết quả chung [#353](https://github.com/thomasMinh1995/firstframe-ai/issues/353) trên cùng phiên bản nghiệm thu. Giữ nguyên các tiêu chí đã chốt. Ca chưa chạy hoặc bị chặn do dịch vụ vẫn cần xác minh.
- [ ] Ghi SHA, liên kết bằng chứng và kết luận cho cả hai nhóm trước khi mở nhánh so sánh. Kết quả [ca 02 trên #924](../verify-story-to-pdf-p0/next-p0.md#case02-924) vẫn trượt v1. [#925](https://github.com/thomasMinh1995/firstframe-ai/pull/925) đã qua staging và phát lại đúng hai nguồn cũ. [Ca 02 riêng trên #925](../verify-story-to-pdf-p0/next-p0.md#case02-925) vẫn trượt v1 và Critic bị chặn do `invalid_card`. [#927](https://github.com/thomasMinh1995/firstframe-ai/pull/927) đã qua staging. Việc phát lại đúng ba nguồn của ca này được kiểm riêng ở môi trường cách ly. [#929](https://github.com/thomasMinh1995/firstframe-ai/pull/929) đã qua staging và xử lý riêng ca 02 trên `877663b7` thiếu nguồn phụ. [#931](https://github.com/thomasMinh1995/firstframe-ai/pull/931) đã qua [staging #931](https://github.com/thomasMinh1995/firstframe-ai/actions/runs/52918314361) tại `846e7872`. Ca 04–06 mới được kiểm bằng phát lại. G0 vẫn chờ [nghiệm thu sáu ca trên phiên bản đã xác minh](../verify-story-to-pdf-p0/next-p0.md#g0-replay). #725, #356 và #353 vẫn mở tại mốc rà. Tách các PR G2 khỏi chuỗi nhập PDF và P0.

## 1. Screenplay Version Comparison · Ưu tiên tiếp theo

**Tình huống nghiệm thu chính** — Tác giả nhập *Vải đầu mùa*, sửa lời mẹ từ “Mẹ cảm ơn con đã đi mua vải.” thành “Ngồi xuống ăn với mẹ đi.” rồi lưu. Khi so v1 với bản mới, họ thấy đúng cảnh bếp và hai câu thoại của MẸ. Hành động kéo ghế giữ nguyên. Đóng phần so sánh, bản đang đọc và bản đã chọn xuất PDF vẫn như trước.

### Trải nghiệm trong Đọc & xuất

1. Thêm **So sánh phiên bản** cạnh bộ chọn hiện có trong [ScreenplayReading.tsx](../../../frontend/app/ScreenplayReading.tsx). Dùng một vùng có thể mở và đóng ngay tại chỗ. Nếu chưa có hai bản phù hợp, giải thích ngắn gọn khi nào có thể so sánh.
2. Dùng [screenplayVersions(saved)](../../../frontend/app/ScreenplayVersions.tsx). Khi mở, lấy **bản đang đọc** làm bản đối chiếu, kể cả khi đang đọc lịch sử. Lấy bản cũ hơn gần nhất cùng kịch bản và cấu trúc làm mốc. Hiện hướng so sánh, ví dụ **Bản 2 → Bản 3**, cùng thời điểm của hai bản. Nếu đang đọc bản đầu tiên, báo chưa có bản trước. Không tự chuyển sang bản mới hơn.
3. Chỉ hiện hai ô **Bản mốc** và **Bản đối chiếu** khi tác giả mở **Chọn cặp khác**. Cho đổi chiều hoặc chọn hai bản lịch sử tương thích. Không cho chọn cùng một bản ở cả hai phía.
4. Chỉ liệt kê cảnh có thay đổi theo thứ tự kịch bản. Mở một cảnh để đọc các khối **Đã thêm**, **Đã bỏ**, **Đã sửa** và thông báo đổi thứ tự nếu có. Với khối sửa, hiện đủ người nói và nguyên văn hai phía. Cho biết khi nội dung trùng nhau. Không cần tô khác biệt từng từ.
5. Tách lựa chọn so sánh khỏi bộ chọn đọc, ảnh và PDF. Nếu có sửa dở, ghi rõ chỉ đang so hai bản đã lưu. Không kích hoạt lưu, khôi phục, tạo checkpoint, ghép bản hay đổi bản xuất. Đóng bằng bàn phím trả tiêu điểm về nút mở. Mobile xếp hai đoạn theo chiều dọc, có nhãn chữ ngoài màu sắc.

### Cách làm tối thiểu

- Một hàm TypeScript thuần `compareScreenplays(base, other)` và một component đọc kết quả. Tính khi mở hoặc đổi cặp. Không thêm thư viện diff, API, bảng dữ liệu, bản sao lịch sử hoặc tác vụ nền.
- Phân biệt ID bản lịch sử, `screenplay.id`, `screenplay.version` và `project.revision`. `current` là tham chiếu có thể đổi. Giữ cặp theo dự án, ID bản được chọn và ID/số phiên bản kịch bản đã mở. Nếu nội dung một bên đổi trong lúc xem, phiên bản biến mất, người dùng chuyển dự án hoặc đăng xuất, xóa kết quả cũ. Khi chọn cặp mới, tính lại từ đúng hai bản. Không tự thay bằng bản khác.
- [Luồng lưu](../../../backend/app/api/routes/projects.py) giữ ID và thứ tự cảnh trong cùng kịch bản. Chỉ ghép khi cùng `screenplay.id` và cùng chuỗi cặp `(scene.id, source_scene_id)`. Khác cấu trúc hoặc khác kịch bản thì cho đọc riêng từng bản. Không đoán theo tiêu đề, vị trí hoặc độ giống văn bản.
- Với dự án nhập, tìm **Bản nhập đã duyệt** bằng `screenplay_versions[].id` khớp `project.import_version_id` theo [cách tạo dự án](../../../backend/app/application/import_project.py). Nếu thiếu ID hoặc không tìm thấy bản tương ứng, vẫn so sánh lịch sử hợp lệ nhưng không tự gán nhãn bản nhập. Không dùng tệp thô hoặc suy từ số 1.
- Ngay sau nhập, `current` và bản nhập có thể cùng `screenplay.id` và `screenplay.version`. Chỉ tính một bản trong vùng so sánh. Sau [khôi phục](../../../backend/app/api/routes/screenplays.py), bản mới có số phiên bản riêng. Giữ cả hai để đối chiếu, báo **Nội dung giống nhau** nếu tiêu đề cảnh và các khối theo thứ tự trùng khớp. Không sửa danh sách lịch sử hay nguồn PDF.
- Theo [kiểu dữ liệu kịch bản](../../../frontend/app/screenplayTypes.ts), đối chiếu `heading` từng cảnh. Trong từng cảnh, lập bảng theo `block.id`, so `kind`, `speaker` và `text` nguyên văn, kể cả dấu và xuống dòng. ID chỉ ở một phía là thêm hoặc bỏ. So thứ tự tương đối của các ID chung để việc chèn một khối không làm mọi khối sau bị báo di chuyển. Nếu ID được tạo lại, hiện bỏ/thêm. Chỉ thay metadata không tính là sửa chữ.
- Đọc các bản thực sự có trong lịch sử. Autosave có thể gộp checkpoint. Không hứa có thể khôi phục từng lần gõ. Giữ hành vi [đọc và xuất theo phiên bản](../screenplay-versions-export/plan.md) nguyên vẹn.

### Tiêu chí đạt

| Ca | Thao tác | Kết quả bắt buộc |
|---|---|---|
| C1 | Với TXT và Fountain, kiểm ngay sau nhập, sau lần sửa và lưu đầu tiên, rồi khôi phục v1 sau nhiều lần sửa. | Lúc đầu chỉ tính một bản. Sau lần sửa đầu, mặc định so v1 → bản mới và chỉ ra đúng câu của MẸ. Sau khôi phục, chọn v1 làm mốc để thấy nội dung trùng dù số phiên bản khác. |
| C2 | Hai cảnh trùng tên, hai câu giống nhau, đổi tiêu đề, người nói, loại khối, dấu tiếng Việt hoặc xuống dòng. | Đúng ID và trường đổi. Không gộp hai câu trùng chữ. |
| C3 | Thêm ở đầu, bỏ ở giữa, đổi thứ tự, thay cả cảnh bằng khối mới, khôi phục bản có chữ trùng. | Phân loại theo quy tắc trên. Không báo cả cảnh đổi vì một lần chèn. Hai bản giống nội dung được báo rõ. |
| C4 | Dự án viết từ ý tưởng, bản đầu tiên, khác cấu trúc, thiếu `import_version_id`, autosave khi so, đổi dự án, sửa dở, đăng xuất. | Không nhận nhầm bản nhập, không ghép sai, không hiện dữ liệu cũ, không mất nháp và không tự lưu. |
| C5 | Đang đọc bản 3 trong lịch sử khi bản 4 là hiện tại. Chọn PDF trước, mở so sánh, đổi chiều rồi đóng và tải lại PDF. Thử VI/EN, bàn phím, 320/390 px và desktop. | Nếu bản 2 tương thích, mặc định hiện 2 → 3. Chỉ hiện hai ô chọn khi mở **Chọn cặp khác**. Giữ đúng bản PDF, lựa chọn đọc và vị trí thao tác. Phép so sánh không gửi request. |
| C6 | Mở hai bản ở giới hạn hợp lệ của Import với provider tắt. | Mở được danh sách, đọc được thay đổi cuối cùng, đóng được và tiếp tục viết. Chỉ dựng chi tiết cảnh đang mở nếu cần. |

## 2. Story Memory · Sau khi so sánh phiên bản đạt C1–C6

**Phạm vi đầu** — Dùng lại [IntentDetails trong AuthorIntentCard](../../../frontend/app/AuthorIntentCard.tsx) ngay trong phần đọc. Chỉ bổ sung nhãn phiên bản, nguồn và liên kết cần thiết. Không tạo màn hình quản lý quyết định riêng.

- Truyền `screenplay.source_outline.source.context` của bản đang đọc vào `IntentDetails` ở chế độ chỉ đọc. Giữ nguyên giới hạn, câu trả lời và câu hỏi còn mở. Phân biệt [nội dung tác giả nhập và lựa chọn được xác nhận](../../../backend/app/api/schemas/provenance.py). Việc sửa tay tên người nói khi nhập không xác nhận cả câu thoại.
- Hiện bản nguồn và cảnh liên quan nếu có. Lịch sử chỉ đọc. Với bản hiện tại, tận dụng lối về Chất liệu, Làm rõ hoặc Dàn cảnh để tác giả sửa tại nguồn. Khi nguồn mới khác bản đang đọc, báo riêng bằng [sourceChanges.ts](../../../frontend/app/sourceChanges.ts). Không trộn hai bản.
- Dự án nhập có thể chưa có ý tưởng. Hiện trạng thái trống, vẫn cho viết tiếp. Không biến mục lục dẫn xuất, người nói, câu hỏi, nội dung AI hay nguyên văn nhập thành quyết định đã xác nhận.
- Chưa lưu thêm bản sao quyết định. Nếu thử với tác giả cho thấy họ cần giữ lý do từ chối hoặc một lựa chọn chưa có chỗ ghi, lúc đó mới thiết kế phần lưu tối thiểu gồm nội dung, trạng thái, nguồn phiên bản và phạm vi. Không suy ngược lý do từ lịch sử sửa.

**Đạt khi** — M1 mở lại sau tải trang vẫn tìm được lựa chọn và nguồn. M2 sửa giới hạn hiện tại rồi xem bản cũ vẫn thấy đúng giới hạn cũ. M3 câu hỏi mở, nguồn chưa rõ và dự án nhập không brief không sinh quyết định giả. M4 xem và đóng không đổi dữ liệu, nháp hoặc bản xuất.

## 3. Impact Analysis · Sau khi Story Memory đạt M1–M4

**Xem nơi liên quan** là tên dùng trên giao diện. Impact Analysis chỉ là tên kỹ thuật trong kế hoạch. Mỗi kết quả nêu cảnh, đoạn nguyên văn và căn cứ cụ thể như **Trùng cụm từ**, **Trùng tên người nói** hoặc **Cùng cảnh nguồn**. Tác giả mở đúng đoạn trong bản đối chiếu để tự đánh giá.

1. Dùng kết quả so sánh để chỉ ra khối đã đổi. Với thay đổi dàn cảnh có `sourceSceneId`, nối đến cảnh đích qua `source_scene_id`. Hiện rõ **Đã thay đổi** và **Cần xem lại** là hai nhóm khác nhau.
2. Cho tác giả chọn một cụm từ cũ hoặc tên người nói để tìm các lần xuất hiện trong bản đối chiếu, kể cả cảnh ở xa. So tên người nói nguyên trường, tìm cụm từ theo nguyên văn. Không tự đồng nhất tên trùng hoặc suy ra quan hệ nhân vật. Dùng ID để mở đúng đoạn, không ghi chỉ mục riêng.
3. Nêu rõ chỉ tìm theo chữ và liên kết nguồn, chưa đánh giá ý nghĩa. Khi không có kết quả, hiện **Không tìm thấy đoạn khớp**. Nếu `screenplaySourceChanges(...).whole` đúng, giữ cảnh báo nguồn chung và ghi rõ chưa khoanh vùng được tác động. Không tự sửa nhiều cảnh hoặc chạy lại bản nháp.

**Đạt khi** — I1 đổi “sinh viên” thành “bác sĩ” ở cảnh 1, tìm được câu còn chữ “sinh viên” ở cảnh 8 và mở đúng khối. I2 câu chỉ nhắc “lịch thi” có thể chưa được tìm thấy, giao diện nói rõ phạm vi tìm. I3 đổi nguồn toàn cục không gắn nhãn sai từng cảnh. I4 điều hướng, đóng hoặc đổi phiên bản giữ nguyên mọi cảnh và bỏ kết quả cũ.

## 4. Chia việc và kiểm chứng

Các nhánh dưới đây dự kiến vào `dev`. Trước khi triển khai, tìm lại issue cùng phạm vi, ghi issue và SHA nền thực tế. Mỗi phần phụ thuộc bắt đầu sau khi phần trước đã vào `dev` và đạt điều kiện tương ứng. Dự toán tính cả test, giữ tối đa 499 dòng thêm và xóa mỗi PR. Chỉ tách thêm khi diff thực tế cần.

| PR dự kiến | Đầu ra và phụ thuộc | Dự toán |
|---|---|---|
| 1 · `feat/screenplay-version-diff` | Sau mục 0. Hàm so sánh và fixture cho C1–C4, C6. Chưa thay đổi giao diện. | 0,5–1 ngày, 180–280 dòng |
| 2 · `feat/screenplay-version-comparison` | Sau PR 1. Vùng so sánh trong Đọc & xuất, kiểm đầy đủ C1–C6. Đây là tính năng đầu tiên bàn giao. | 1–2 ngày, 300–450 dòng |
| 3 · `feat/story-memory-view` | Sau PR 2 và C1–C6. Đọc quyết định theo phiên bản, kiểm M1–M4. | 1–1,5 ngày, 200–350 dòng |
| 4 · `feat/screenplay-change-impact` | Sau PR 3 và M1–M4. Liệt kê nơi liên quan, kiểm I1–I4. | 1–2 ngày, 250–420 dòng |

Ước lượng một kỹ sư, 1,5–3 ngày cho tính năng đầu tiên, 3,5–6,5 ngày cho cả ba. Chưa gồm Import, P0, thời gian chờ CI, review và thử với người viết. Không cần ngân sách gọi model cho phạm vi này. Dự phòng riêng 1–2 ngày cho checklist chỉ đọc sau PR 4, gồm kiểm K1–K2 khi tắt AI và Mực. Tách lưu việc cá nhân thành phần bàn giao riêng sau đó, dự toán sau khi kiểm cách lưu và phục hồi. Không gộp thay đổi ghi vào bốn PR nền.

### Kiểm tra khi triển khai

- Checkout sạch, không dùng `.env` của repo. Dùng SQLite tạm và [fixture Workspace](../../../backend/tests/ui_workspace_fixture.py), tắt provider. Viết test trước mỗi thay đổi, ghi lỗi đúng phạm vi trên SHA nền và chạy lại cùng lệnh sau sửa.
- Chạy unit test bằng `pnpm test` từ `frontend/`. [Trình chạy test](../../../frontend/scripts/test.cjs) biên dịch TypeScript và truyền đường dẫn đầu ra cho `tests/source-changes.cjs` cùng `tests/screenplay-version-diff.cjs` dự kiến ở PR 1. Nếu hàm so sánh chưa được Workspace import ở PR 1, thêm tệp TypeScript tương ứng vào danh sách biên dịch hiện có để test chạy độc lập với PR 2.
- Chạy riêng các bài kiểm tra trình duyệt trên server QA cách ly khi từng PR bổ sung tệp tương ứng. PR 2 dùng `node tests/screenplay-version-comparison.browser.cjs`, PR 3 dùng `node tests/story-memory.browser.cjs`, PR 4 dùng `node tests/screenplay-change-impact.browser.cjs`. Chạy lại lịch sử và PDF trên fixture nhập đã nghiệm thu.
- Trước mỗi PR, chạy các lệnh sau từ `frontend/` và kiểm diff toàn nhánh so với `origin/dev`. Nếu thay hợp đồng lưu hoặc xuất, dừng để đánh giá lại phạm vi và kiểm backend tương ứng.

```sh
node tests/screenplay-selection.browser.cjs
node tests/screenplay-history-restore-link.browser.cjs
node tests/saved-library.browser.cjs
pnpm run test:browser:screenplay-mobile
pnpm typecheck && pnpm lint && pnpm test && pnpm build && git diff --check
```

**Kiểm giá trị sau từng phần** — Cho người viết thử cùng tác vụ với luồng cũ và mới. Đo thời gian tìm đúng thay đổi, số lần mở nhầm bản, khả năng tìm lại quyết định và số đoạn liên quan bị bỏ sót. Ghi nhận riêng trường hợp họ cần suy luận vượt quá tìm chữ. Không ghi nội dung tác phẩm vào log. Nếu tính năng không giúp hoàn thành tác vụ, sửa trải nghiệm trước khi thêm cơ chế mới.

**Dừng và khôi phục** — Dừng mở rộng nếu ghép sai bản, nhầm nguồn tác giả, lộ nội dung giữa dự án, làm mất sửa dở hoặc đổi bản PDF. Hoàn tác phần giao diện gây lỗi bằng PR riêng khi được phép. Kiểm lại hai dự án, lịch sử, nháp và PDF đã chọn. Không phục hồi đè dữ liệu tác giả. Bốn PR nền và checklist chỉ đọc không cần chuyển đổi dữ liệu. Phần lưu việc kiểm tương thích và khôi phục riêng.

## 5. Phạm vi AI ở G2

Giữ nguyên các bộ kiểm continuity và giới hạn hiện hành. Hoãn Continuity Agent, Revision Agent, endpoint AI mới, bộ nhớ vector, MCP và việc đổi model. Nếu người viết thường xuyên bỏ sót liên hệ ngữ nghĩa như “lịch thi”, thu thập ca đã được phép dùng và so cách tìm hiện tại với một lượt AI chỉ đọc có dẫn chứng. Chỉ thử Agent khi chứng minh được việc tự chọn thêm ngữ cảnh mang lại lợi ích đủ lớn về số lỗi tìm được, báo sai, thời gian và chi phí. Bất kỳ đề xuất sửa nào cũng phải qua xem trước và xác nhận của tác giả.

<a id="personal-checklist"></a>

## 6. G2 · Checklist và việc cá nhân

Hiện một dòng hiện tại. Khi mở rộng, đếm riêng việc cá nhân chưa xong và số cảnh còn cần xem. Mỗi việc có ID ổn định theo người và dự án. Cho phép việc chung không gắn cảnh. Nếu gắn nguồn, giữ phiên bản, ID cảnh và khối khi có. Không ghép theo số thứ tự.

| Nhóm | Nguồn và người quyết định | Tương tác |
|---|---|---|
| Đang làm | Trạng thái thật của FirstFrame, gồm đang lưu, lỗi và đã lưu | Mở bước còn thiếu. Lỗi lưu không thành hoàn tất. |
| Của tôi | Việc do tác giả tạo. Trước khi bật lưu việc, chỉ hiển thị lựa chọn sẵn có và nguồn | **Thêm việc**, **Xong**, **Mở lại** ở G2 P1. Tự lưu kịch bản hay hoàn thành tour không đổi trạng thái việc. |
| Cần xem | Liên hệ trực tiếp G2, cảnh báo biên tập có nguồn khi tính năng tương ứng đạt | Đến đoạn. **Bỏ qua** chỉ ẩn trong phiên. **Có chủ ý** chỉ áp dụng với cảnh báo đủ điều kiện, không tự hoàn tất việc cá nhân. |

**Phần đọc** — Đổi phiên bản phải tính lại liên hệ. Mất đích thì báo **Cần xem lại**, giữ nháp và cho quay lại. Không thêm API cho phần đọc. [Mực](../muc-adaptive-guidance/plan.md) dùng cùng đích điều hướng. Kiểm K1–K2 cả khi Mực và AI tắt. Khi G8b mở [góp ý Critic ba nguồn](../muc-adaptive-guidance/plan.md#u5-critic), giữ riêng đích sửa và hai nguồn đối chiếu. U5a cho quay lại nháp ngoài nguồn nếu góp ý còn khớp. U5b chặn cả ba đích cũ khi đầu vào thay đổi, kể cả trước lúc lưu. Mực không can thiệp vào tự lưu. Sau khi lưu, FirstFrame xác minh lại toàn bộ căn cứ, quyền và phiên bản trước khi cho chọn lại.

**Phần ghi G2 P1** — Dùng lệnh riêng theo người và dự án. Lưu tiêu đề, trạng thái, liên kết nguồn tùy chọn và phiên bản của việc. Kiểm quyền và phiên bản việc tại máy chủ. Một mã thao tác chỉ tạo hoặc cập nhật một lần. Không gửi lại toàn bộ kịch bản, đổi bản xuất hay gọi model. Tải lại phải giữ trạng thái. Hai tab cùng sửa một việc thì báo xung đột, giữ nhập dở và cho đối chiếu. Việc khác vẫn thao tác được.

- Tác giả là người duy nhất chuyển **Đang làm** ↔ **Xong** cho việc của họ. Khi nguồn mất, giữ việc và trạng thái, cho gắn lại có xác nhận. Đổi thứ tự cảnh không làm mất việc.
- Khi mất mạng hoặc chưa xác nhận lưu, hiện **Chưa lưu** và giữ nháp. Khi tắt ghi, giữ đọc và điều hướng. Chạy [R1 và K1a–K1b](../feature-film-screenwriting/acceptance.md#personal-tests) trước khi bật lưu việc. G2 phần đọc, G3 và tour không phụ thuộc vào lệnh ghi này.

<a id="memory-lifecycle"></a>

## 7. G3 · Quyết định và khóa theo phạm vi

Chỉ mở sau khi có nhu cầu lưu quan hệ qua nhiều lần sửa. Ghi ID, chủ, dự án, phiên bản nguồn, loại nguồn (tác giả viết, AI đề xuất, tác giả sửa và duyệt), phạm vi, trạng thái và quyết định bị thay thế. Cảnh phát sinh ý tưởng khác với phạm vi áp dụng. Chọn rõ toàn phim, nhân vật, cảnh hoặc khối. Không tự mở rộng.

| Hành động | Hiệu lực |
|---|---|
| Dùng | Áp dụng cho thao tác hiện tại. Khi thay văn bản phải xem trước và duyệt. Không tự tạo trí nhớ lâu dài. |
| Ghi nhớ | Lưu sau xác nhận của tác giả. Có thể sửa, thay thế hoặc thu hồi, vẫn tra được đúng phiên bản. |
| Khóa | Chọn phạm vi và thứ cần giữ. Chỉ tác giả có quyền mới được mở khóa có chủ đích. Không tự khóa suy luận hay sở thích. |
| Mở khóa | Xác nhận đúng ID, phiên bản và loại khóa. Trở về **Ghi nhớ**, giữ nguyên các khóa khác và nguồn. |
| Thu hồi | Ngừng áp dụng quyết định đã ghi nhớ. Nếu còn khóa, yêu cầu mở khóa trước. Giữ lịch sử có quyền truy cập, không sửa lại bản thảo. |

**Vòng đời** — Dùng một lần kết thúc cùng thao tác. Tác giả có thể ghi nhớ trực tiếp từ nguồn. Khi chọn Khóa trên mục mới, hiển thị và xác nhận cả nội dung sẽ lưu và phạm vi khóa. Sửa quyết định đã ghi nhớ tạo phiên bản kế tiếp, đánh dấu bản trước đã thay thế. Quyết định bị khóa cần mở khóa trước khi sửa. Không tái kích hoạt quyết định đã thu hồi khi khôi phục kịch bản cũ. Muốn dùng lại, tác giả xác nhận quyết định mới có liên kết nguồn.

Mỗi thay đổi lâu dài tăng phiên bản quyết định, làm cũ danh sách ảnh hưởng và gợi ý phụ thuộc. Kiểm lại khi đọc từ cache, khi nhận kết quả AI và ngay trước áp dụng. Ngăn thao tác từ tab cũ hoặc người khác. [M5–M9](../feature-film-screenwriting/acceptance.md#memory-tests) kiểm vòng đời này ở G3, giữ M1–M4 chỉ đọc ở G2.

**Bảo vệ khi ghi** — Kiểm riêng nguyên văn, định danh người nói và hành động đã chọn. Không suy ra khóa người nói chỉ từ chữ. Với khóa ý nghĩa, hiển thị ràng buộc và yêu cầu tác giả xác nhận tính tương thích khi chưa xác minh được. Nếu mâu thuẫn thì dừng để tác giả đổi quyết định hoặc mở khóa. Kiểm cả sửa tay, nhận gợi ý và khôi phục. Không cản lưu nháp riêng khi đang giải quyết xung đột.

**R1 và R3** — Tận dụng kiểm chủ và `expected_revision` của [project store](../../../backend/app/application/project_store.py). Chỉ cập nhật phần được yêu cầu. Kiểm nguyên tử bản nguồn, đích và phiên bản quyết định khi ghi. Nếu bản đã đổi, trả 409, giữ nháp, nạp phần mới và cho đối chiếu lại. Gửi lại cùng thao tác không được ghi hai lần. Giữ lịch sử đọc được khi tắt ghi. Kiểm trên hai tab, hai người và hai dự án.

<a id="context-manager"></a>

## 8. G4a · Context Manager của FirstFrame

Áp dụng [điều kiện riêng cho PDF v2](../feature-film-screenwriting/plan.md#pdf-v2-ai) trước khi chọn dữ liệu gửi đi. Khi bị chặn, giữ tìm trực tiếp và đọc nguồn tại G2.

1. Nhận tác vụ, chủ thể có quyền, dự án, phiên bản kịch bản và ý đồ, đích và mốc thông tin được phép biết. Dùng chung quy tắc cho Writer, Critic, Impact, Góp ý AI, sửa câu, tiếp tục và thử lại.
2. Lọc theo quyền, thời điểm và phạm vi. Giữ khóa bắt buộc, yêu cầu rõ của tác giả tương thích với khóa, nội dung đã duyệt, rồi mới đến sở thích tác giả sửa và suy luận được phép ở [G7](../creative-profile-personalization/plan.md). Mục hồ sơ chỉ áp dụng cho gợi ý sáng tác. Khi hai quyết định bắt buộc xung đột, hỏi tác giả xử lý. Không tự chọn theo ngày mới nhất.
3. Đóng gói theo hạn mức từng tác vụ. Gắn ID nguồn, lý do chọn hoặc loại, phiên bản quy tắc. Tách văn bản nguồn khỏi chỉ dẫn. Không gửi bí mật tương lai cho Writer. Thiếu nguồn bắt buộc, vượt trần hoặc phạm vi chưa rõ thì dừng trước gọi. Không ghi văn bản vào log.
4. Bộ định tuyến hiện có chọn cấu hình theo tác vụ. Kiểm nguồn trả về, bỏ kết quả sai phiên bản, không tự đổi provider. Kiểm R2 trên dữ liệu giả trước khi đo riêng từng model theo G6.

**Nghiệm thu G4a** — Tắt phân tích ngữ nghĩa khi kiểm T6–T7, R2 và đối chứng A/D cho từng tác vụ. Kết quả đủ điều kiện dùng cho tác vụ tương ứng ngay cả khi chưa đo K3. Kiểm lại quyền và nguồn khi đổi cấu hình hoặc phiên bản. Với Impact và sửa một câu, [kiểm nguồn ngoại tuyến](../feature-film-screenwriting/acceptance.md#g4a-source-tests) riêng từng tác vụ. Mỗi vòng đề xuất 10/10 gói đúng và 5/5 ca dừng đúng, không gọi model, không ghi kịch bản. Trượt Impact thì giữ tìm trực tiếp. Trượt sửa câu thì giữ sửa tay. Xem [hai quyết định G4](../feature-film-screenwriting/acceptance.md#g4-decisions).

## 9. G4b · Phân tích ảnh hưởng ngữ nghĩa

Chỉ thử khi G4a đạt cho đường phân tích. Kiểm R2 trên đường này và nghiệm thu riêng bằng K3. Cho phép tắt độc lập cả gọi theo yêu cầu và quét sau lưu. Khi chưa đạt hoặc bị tắt, bỏ phản hồi đến muộn, gỡ liên hệ ngữ nghĩa khỏi checklist và giữ kết quả tìm trực tiếp của G2.

**Thử ảnh hưởng** — Khi G2 bỏ sót ca có đáp án, thử theo yêu cầu trên cùng cặp bản hoặc thay đổi ý đồ. Giữ danh sách cảnh thực sự đã đổi riêng. Mỗi cảnh nghi bị ảnh hưởng phải có nguồn thay đổi, đích, trích đoạn kiểm được và lý do. Tách mâu thuẫn, thiếu chi tiết và câu hỏi cần tác giả xác nhận. Thiếu bằng chứng thì giữ ở trạng thái chưa đủ dữ liệu. Tùy chọn chạy sau lưu mặc định tắt, gộp thay đổi và hủy kết quả cũ khi có bản mới.

<a id="intentional-finding"></a>

## 10. Cảnh báo biên tập · Có chủ ý

**Phạm vi** — G4b hoặc G5 cho phép tác giả xác nhận một chi tiết có chủ đích, ví dụ nhân vật cố tình nói dối. FirstFrame không tự suy ra lựa chọn này. Chỉ áp dụng cho một vấn đề có bằng chứng. Không ẩn lỗi lưu, sai quyền, dữ liệu hỏng, vi phạm khóa, nguồn chưa xác minh hoặc điều kiện chặn xuất. Không biến ngoại lệ thành luật truyện, khóa, việc cá nhân hay mẫu học G7.

| Tác giả chọn | Khi mở lại |
|---|---|
| **Bỏ qua** | Ẩn trong phiên, không tạo quyết định lâu dài. |
| **Để sau** | Giữ trong danh sách còn mở, giữ nháp và vị trí, không nhắc lại trong phiên. |
| **Có chủ ý** | Sau khi lưu, chuyển sang nhóm đã xử lý, giữ lý do nếu tác giả nhập. Không nhắc lại cùng vấn đề khi căn cứ còn khớp. |
| **Mở lại** | Thu hồi ngoại lệ theo ID. Nếu vấn đề vẫn tồn tại thì đưa lại vào danh sách cần xem. Không tự sửa văn bản. |

**Đối chiếu khi quét lại** — Lưu theo tác giả, dự án, mã vấn đề ổn định, loại, đích và tập căn cứ liên quan (nguồn, đoạn, người nói, quyết định và phạm vi). Ghi phiên bản khi xác nhận và phiên bản phản hồi. Không nhận diện chỉ bằng câu mô tả AI, tiêu đề cảnh hay ID lượt quét. Đổi cách diễn đạt của cảnh báo hoặc sửa cảnh không liên quan không làm mất xác nhận. Cùng câu nhưng khác người, đích hoặc loại lỗi vẫn phải được xét riêng.

**Không ghi chồng quyết định** — Khi chọn **Có chủ ý**, đóng đề xuất gắn riêng với cảnh báo đó và giữ phần tác giả đang sửa để họ có thể mở lại. Không áp dụng nháp. Những đề xuất khác trong cùng cảnh vẫn giữ trạng thái riêng.

Ở [K4g](../feature-film-screenwriting/acceptance.md#k4g-tabs), hai tab có thể cùng thấy một phiên bản kịch bản dù phản hồi đã đổi. Máy chủ kiểm phiên bản phản hồi và trạng thái đề xuất trong cùng giao dịch với lần duyệt. Nếu tab kia đã lưu **Có chủ ý**, từ chối lệnh cũ kể cả khi gửi lại. Giữ nháp để đối chiếu, không ghi câu, lịch sử duyệt hay mẫu học. Tải lại trạng thái trước khi tác giả chọn **Mở lại**.

Khi bằng chứng, ý đồ hoặc khóa liên quan thay đổi, vô hiệu ngoại lệ cũ và kiểm lại. Nếu vấn đề còn hoặc thiếu căn cứ để so khớp, đưa vào **Cần xem lại**. Nếu đã hết, đóng kết quả cũ, không tạo cảnh báo giả. Không tự hồi sinh phản hồi đã thu hồi khi khôi phục kịch bản. Kiểm quyền, phiên bản và kết quả đến muộn theo R1. Lỗi lưu giữ mục mở. Khi tắt tính năng, giữ lịch sử và không âm thầm lọc cảnh báo. Chấm K3 và Critic trên kết quả trước lọc, báo số mục đã xác nhận riêng.

## 11. G5 · Tiếp tục duyệt nhiều cảnh

Tác giả có thể chọn thủ công hoặc tìm trực tiếp qua G2 khi G4a đạt cho tác vụ sửa. Chỉ dùng liên hệ ngữ nghĩa khi G4b đạt. Giữ [phạm vi một câu](../feature-film-screenwriting/plan.md#sentence-approval) và [kiểm lại sau mỗi lần ghi](../feature-film-screenwriting/plan.md#multi-scene-review).

- Lưu riêng từng mục theo người, dự án và ID đề xuất. Giữ liên kết nguồn có phiên bản, bản AI gốc, nháp tác giả đã lưu, phiên bản nháp, lần duyệt và trạng thái. Lưu nháp không áp dụng vào kịch bản. Bảo toàn nháp khi đổi cảnh hoặc mất phản hồi. Nếu chưa lưu được, báo rõ và cho thử lại trước khi rời.
- Xếp **Chờ duyệt**, **Đang sửa**, **Để sau** và **Cần xem lại** vào nhóm mở. Một cảnh có nhiều mục chỉ tính một lần nếu còn bất kỳ mục mở nào. **Đã duyệt** và **Có chủ ý** được tra cứu riêng. Bỏ qua trong phiên không làm giảm số việc còn lại lâu dài.
- Đổi phiên bản, mở lại, hoàn tác hoặc nhận phản hồi muộn đều phải kiểm lại căn cứ. Chặn duyệt khi chưa chắc chắn. Hiển thị nguyên văn mới cạnh nháp cũ. Tác giả tự quyết định chỉnh lại, tạo đề xuất mới hoặc giữ nháp. Không tự chuyển câu sang vị trí mới. [K4e–K4h](../feature-film-screenwriting/acceptance.md#k4-cases) kiểm toàn bộ hành trình.

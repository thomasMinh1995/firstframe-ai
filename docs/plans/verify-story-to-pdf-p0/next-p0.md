# Kế hoạch xử lý P0 sau lô QA ngày 28/12/2026

Ngày lập 29/12/2026 · Bản tham chiếu tại máy `dev` [bbd4a870](https://github.com/thomasMinh1995/firstframe-ai/commit/bbd4a870ad3a87b313ff187c0145b14a6c887962) · Mốc lập kế hoạch ban đầu.

<a id="g0-replay"></a>

## Cập nhật 01/01/2027 · G0 chưa đạt

**31/12/2026 · [Ngoại tuyến #948 và #949](../feature-film-screenwriting/g0-g1-96d16c6f.md#g0)** · Từng SHA khớp checksum bộ 4+2, thử lưu và đọc lại 6/6 đầu vào trong SQLite tạm. #704 giữ 12/12 và loại 32/32 trên #948. Phát lại BK-07 trên hai SHA đạt 7/7 ở hai nhóm chính. Nhóm mở rộng khớp 4/4 nội dung và 3/4 nhãn. `gate-question` trả `uncertain` thay vì `aligned`. Chưa chạy Gemini.

<a id="g0-candidate"></a>

**Sau [#1019](https://github.com/thomasMinh1995/firstframe-ai/pull/1019) · Đề xuất [`7268a1e8`](https://github.com/thomasMinh1995/firstframe-ai/commit/7268a1e83a5754c2c9e80a769e15a5c41b903af2) cho lô G0** · [Triển khai đạt](../feature-film-screenwriting/acceptance.md#g0-after-1019). Chưa khóa bản phục vụ. #1019 chỉ đổi 17 tệp Markdown so với #1017. Giữ bằng chứng cũ theo đúng SHA.

**01/01/2027 · Chọn bản nghiệm thu G0 theo SHA và chính sách sửa**

[Staging #998](https://github.com/thomasMinh1995/firstframe-ai/actions/runs/53128922554) đã đạt tại `67ae4417`. Trước lô mới vẫn phải kiểm phiên bản đang phục vụ và ghi bằng chứng hai cờ trên từng backend.

- [#971](https://github.com/thomasMinh1995/firstframe-ai/pull/971) · `0980d0ec` bổ sung kiểm bằng chứng xưng hô. [Kiểm trình duyệt](https://github.com/thomasMinh1995/firstframe-ai/actions/runs/53088060705/job/164392965943) hết thời gian chờ ở bước đọc PDF tổng hợp. [Staging](https://github.com/thomasMinh1995/firstframe-ai/actions/runs/53088060733) dừng khi chờ CI.
- [#970](https://github.com/thomasMinh1995/firstframe-ai/pull/970) · `146e3293` chứa #971 và phiếu hai cờ. [Checks](https://github.com/thomasMinh1995/firstframe-ai/actions/runs/53089028053), [Mobile](https://github.com/thomasMinh1995/firstframe-ai/actions/runs/53089028056) và [Staging](https://github.com/thomasMinh1995/firstframe-ai/actions/runs/53089028090) đạt trên bản này.
- [#972](https://github.com/thomasMinh1995/firstframe-ai/pull/972) · `49aaf021` thêm mục 17. [Checks](https://github.com/thomasMinh1995/firstframe-ai/actions/runs/53090000367) và [Mobile](https://github.com/thomasMinh1995/firstframe-ai/actions/runs/53090000382) đạt. Kiểm [Staging](https://github.com/thomasMinh1995/firstframe-ai/actions/runs/53090000358) và xác minh bản đang phục vụ trước khi đo. [Hai ca Critic](#g0-critic-971-972) còn chờ chấm nội dung.

**Bằng chứng các bản trước**

[Checks](https://github.com/thomasMinh1995/firstframe-ai/actions/runs/53072720429) và [Mobile](https://github.com/thomasMinh1995/firstframe-ai/actions/runs/53072720472) đã đạt trên `599ff3cb`. Sau khi [triển khai staging](https://github.com/thomasMinh1995/firstframe-ai/actions/runs/53072720438) thành công, vẫn cần kiểm cấu hình thực chạy.

[#967](https://github.com/thomasMinh1995/firstframe-ai/pull/967) đã vào `dev` tại [`31b5cb0e`](https://github.com/thomasMinh1995/firstframe-ai/commit/31b5cb0ec16e1ffe01a7a1ecbe96b4a2a41ced75). [Checks](https://github.com/thomasMinh1995/firstframe-ai/actions/runs/53080021047), [Mobile](https://github.com/thomasMinh1995/firstframe-ai/actions/runs/53080020543) và [Staging](https://github.com/thomasMinh1995/firstframe-ai/actions/runs/53080020580) đã đạt. Chưa có biên bản xác minh hai cờ trên backend đang phục vụ.

[Phát lại #953](pr-14-body.md) dừng vì khóa của yêu cầu sửa ở ca 06 thay đổi. [#955](https://github.com/thomasMinh1995/firstframe-ai/pull/955) đã vào [dev c79c96c5](https://github.com/thomasMinh1995/firstframe-ai/commit/c79c96c5d947787a2057b9299d25d79335f57230) sau P37. Cả 4 kiểm tra CI trên [7cc5c4dc](https://github.com/thomasMinh1995/firstframe-ai/commit/7cc5c4dceb6a79fa4288b7bc847957cb7c0eff5c) đạt. [Phép đo #803](../outline-repair-diagnostics/plan.md) kiểm bằng chứng và hướng di chuyển khi tự sửa dàn cảnh.

[Ca 06 sau #962](pr-15-body.md) đi tới `outline_cut_review` sau lần tạo đầu. Không có bản ghi tương ứng nên dừng trước khi gửi. Không thay bằng phản hồi sửa cũ. [#961](https://github.com/thomasMinh1995/firstframe-ai/pull/961) và [#964](https://github.com/thomasMinh1995/firstframe-ai/pull/964) chỉ thử luồng rà yêu cầu và bàn giao bằng chứng khi bật riêng. Kết quả giả lập chưa xác nhận chất lượng kịch bản mới.

| Phiếu trước lô #353 | Điều kiện để bắt đầu | Bằng chứng trên bản đang chạy |
|---|---|---|
| Phiên bản | Xác minh ứng viên `7268a1e8` hoặc chọn lại một SHA có đủ thay đổi cần đo trong [bảng phiên bản](#g0-versions). Ghi SHA frontend, backend, hai image và thời điểm xác minh trước khi gửi. | Chưa khóa SHA cho sáu ca |
| Chính sách | Với bản có #1015 tại mốc này, yêu cầu `author_scene_policy=36`, `outline_cast_policy=2`, `outline_repair_policy=7`, `writer_prompt_version=screenplay-scene-v57-performance-range`. Kiểm [nháp khác phiên bản](#g0-versions), [nháp cùng v7](#g0-v7-cross-sha) và [prompt từng công đoạn](#g0-scene-craft). | Chưa đối chiếu cấu hình lượt mới trên bản phục vụ |
| Rà yêu cầu | `FIRSTFRAME_OUTLINE_SEMANTIC_REVIEW` tắt, không có `outline_semantic_review` trong cấu hình | Chưa xác nhận |
| Tự nối 503 | `FIRSTFRAME_DRAFT_AUTO_RETRY` tắt, không có `auto_continue_at` | Chưa xác nhận |

1. Đối chiếu từng dòng trên cùng SHA đã triển khai. [Chọn đúng phiên bản sửa dàn cảnh](#g0-repair-1003). [Xác minh riêng hai cờ backend](#g0-backend-flags) và lưu bằng chứng trước và sau lô. Chưa đủ bằng chứng thì giữ G0 ở bước ngoại tuyến. Tách thử nghiệm ngữ nghĩa và phục hồi 503 khỏi lô chính thức.
2. Kiểm [Scene Craft và nháp theo từng cấu hình](#g0-scene-craft). Kiểm lượt đang dở, gồm thao tác tiếp tục nháp 35 trên bản chạy quy tắc 36. Lượt khác cấu hình phải giữ bản lưu đọc được và trả `configuration_changed` khi tiếp tục. Không nối với khóa mới. Kiểm sáu ca bằng provider giả và đối chiếu ca 06 từ điểm lệch đầu tiên trước khi chạy thật.
3. Ghi SHA, chính sách, cấu hình và bằng chứng vào phiếu. Nếu đổi SHA, chính sách hoặc một trong hai cờ trong lô, dừng và giữ riêng kết quả. Khi đủ điều kiện, bắt đầu lô mới đủ sáu ca. Không ghép kết quả hai phiên bản.

**Lô tiếp theo** · Khi có lịch riêng, kiểm lại SHA, chính sách, dịch vụ, trace và dự phòng 96 lượt miễn phí. Sáu dự án mới cùng SHA, tối đa 16 lần gửi mỗi ca. Theo dấu `2/action-2` (#725), kiểm góp ý mới (#356) và chấm v1 (#353) từ Writer đến PDF. Giữ các ca phát lại ngoài lô.

<a id="g0-scene-craft"></a>

### Scene Craft · [#979](https://github.com/thomasMinh1995/firstframe-ai/issues/979)

[Hợp đồng khối #981](../scene-block-contract/plan.md), [chỉ dẫn #983](../scene-craft-guidance/plan.md), [điểm dừng #984](../scene-speech-timing/plan.md), [hành động #986](../scene-action-slots/plan.md) và [Writer #988](../scene-ordered-preview/plan.md) đã vào dev. Từ `49aaf021` tới `a6742c16`, bốn prompt thay đổi và ba prompt được thêm. [Cấu hình nháp](../../../backend/app/application/draft_workflow.py) tính dấu băm toàn bộ tệp Markdown trong thư mục prompt.

**[Hồi quy S3 · #991](../scene-voice-regression/plan.md)** · 60/60 ca với provider giả tại `a534bd0d`. Giữ nguyên hành vi Writer. Đối chiếu lời bắt buộc nguyên văn, khoảng lặng và điểm cắt với nhánh cho phép diễn đạt tương đương. Khi có dữ liệu thật, ghi riêng model, công đoạn, ngôn ngữ, luồng thường hoặc streaming và trường hợp tác giả đã sửa. Không cộng điểm giả lập vào #353.

| Ca độc lập trên bản sao | Kỳ vọng trước khi nghiệm thu |
|---|---|
| Nháp được phép nối, cùng nguồn và cấu hình | Giữ khả năng tiếp tục, không lặp bước đã hoàn tất. Dùng provider giả để đếm lượt gọi. |
| Giữ `36/2/2`, chỉ thay bộ prompt #972 → #988 | Giữ nháp đọc được. [Chặn tiếp tục](../../../backend/app/application/draft_progress.py) bằng `configuration_changed` trước khi gửi, kể cả khi model không dùng prompt mới. |
| Giữ bộ prompt và các tham số khác, chuyển `7170f971` → `9741b083` | Kiểm riêng chính sách sửa 2 → 3 và chiều ngược lại theo [phiếu #803](#g0-repair-975). |

- [ ] Với mỗi công đoạn, ghi SHA, provider, model, ngôn ngữ, cấu hình, dấu băm prompt, mã ca và trace đã lọc. Dùng cùng đầu vào để đối chiếu xem trước và luồng Writer. Kiểm đúng người, vật, số lần, thứ tự hành động và thoại, lời khóa, khoảng lặng và điểm dừng. Giữ quyết định còn mở trong góp ý. Sai một điều kiện thì ghi bước sai đầu tiên.
- [ ] Với Ollama `qwen2.5:7b` tiếng Việt, thử cả ca đủ điều kiện sắp khối lẫn ca phải giữ đường cũ do mơ hồ, thiếu chỗ hoặc tác giả đã sửa. Kiểm Gemini và các cấu hình khác theo đường thực dùng. Không suy rộng kết quả giữa các model hay thêm lượt gọi vào lô #353.
- [ ] Báo riêng hồi quy giả lập và chất lượng đầu ra thật. Không cộng ca mẫu vào 6/6. Đổi cấu hình trong lô thì dừng, giữ kết quả và chọn lại bản.

<a id="g0-repair-975"></a>

### Chọn phiên bản sửa dàn cảnh · #803

Bảng dưới ghi mốc v2 và v3. Xem [v4 của #995](#g0-repair-995), [v5 của #1003](#g0-repair-1003) và [bảng chọn bản v5–v7](#g0-versions).

[#975](https://github.com/thomasMinh1995/firstframe-ai/pull/975) đã vào `9741b083`. [Kiểm ngoại tuyến](../outline-pull-retry/plan.md) đạt 63/63 với bộ mở rộng. Hai bản sửa mơ hồ vẫn bị chặn. [Checks](https://github.com/thomasMinh1995/firstframe-ai/actions/runs/53105224753) và [Mobile](https://github.com/thomasMinh1995/firstframe-ai/actions/runs/53105224774) đạt. [Staging #975](https://github.com/thomasMinh1995/firstframe-ai/actions/runs/53105224752) đã triển khai thành công. Còn đối chiếu hai image, hai cờ và cấu hình lượt mới trên từng backend trước khi chọn bản.

Đọc theo thứ tự `author_scene_policy` / `outline_cast_policy` / `outline_repair_policy` trong [cấu hình lượt mới](../../../backend/app/application/draft_workflow.py). Ghi cả ba giá trị thực đo và SHA vào phiếu.

| Trường hợp | Cấu hình | Quyết định |
|---|---|---|
| Mốc #972, [#975](https://github.com/thomasMinh1995/firstframe-ai/pull/975) còn mở | `36/2/2` | Mốc lịch sử. Không ghép với kết quả v3. |
| #975 đã merge nhưng chưa xác nhận triển khai hoặc chưa kiểm bản đang chạy | Chưa xác nhận | Dừng trước khi gửi. Đối chiếu hai image, ba chính sách, hai cờ và nháp cũ. |
| Bản dùng v3 của #975 đã xác minh, chưa có #995 | `36/2/3` với `outline_repair_policy=3` | Mốc trước #995. Giữ riêng bằng chứng cũ, không nối lô sang v4. |

- [ ] Trước khi chuyển, phát lại ngoại tuyến ca lệch số lần kéo. Kiểm số lần và thứ tự trên cùng con trượt, giữ cảnh đúng và giới hạn một lần tự sửa. Phản hồi còn mơ hồ phải bị chặn. Không dùng lại phản hồi khi khóa yêu cầu sửa đã đổi.
- [ ] Nháp v2 vẫn đọc được trên bản v3. Thử tiếp tục phải trả `configuration_changed` trước khi gọi provider. Tạo lượt mới, không nối nháp v2 bằng v3. Nếu quay lại v2, kiểm lại cấu hình và nháp theo chiều ngược lại. Không ghép điểm giữa hai phiên bản.

<a id="g0-versions"></a>

### Chọn và giữ một bản cho lô 4+2

Đối chiếu [cấu hình nháp](../../../backend/app/application/draft_workflow.py) và [Writer](../../../backend/app/application/screenplay_writing.py) trên đúng SHA. Bảng ghi các bản đã tích hợp. Một workflow thành công chỉ xác nhận lần triển khai đó. Luôn đối chiếu phiên bản đang phục vụ.

| Mốc trên dev | Chính sách · Writer | Thay đổi cần phân biệt |
|---|---|---|
| #1003 `4323b273` và #998 `67ae4417` | `36/2/5` · `screenplay-scene-v55-solo-preparation` | [Phiếu v4 ↔ v5](#g0-repair-1003) |
| [#1012](../scene-evidence-and-rhythm/plan.md) · [`3c1f4759`](https://github.com/thomasMinh1995/firstframe-ai/actions/runs/53132266836) | `36/2/6` · `screenplay-scene-v56-reaction-limit` | Thứ tự, căn cứ thẻ và nhịp diễn |
| [#1010](https://github.com/thomasMinh1995/firstframe-ai/pull/1010) · [`e59dc39d`](https://github.com/thomasMinh1995/firstframe-ai/actions/runs/53146049956) | `36/2/6` · v56 | PR chỉ tài liệu. Phiếu v5 trong PR mô tả mốc #998 |
| [#1015](../scene-continuity-and-duration/plan.md) · [`6e60e478`](https://github.com/thomasMinh1995/firstframe-ai/actions/runs/53148190386) | `36/2/7` · `screenplay-scene-v57-performance-range` | Đặt trước khi buông, chữ tiếng Việt, câu hỏi và thời lượng |
| [#1014](../shared-task-parent/plan.md) · [`e7649486`](https://github.com/thomasMinh1995/firstframe-ai/actions/runs/53149267967) | `36/2/7` · v57 | Đổi chỉ dẫn Story Plan và cách xác minh người cùng thực hiện |
| [#1017](../partial-address-clarification/plan.md) · [`57e4ead3`](https://github.com/thomasMinh1995/firstframe-ai/actions/runs/53151319841) | `36/2/7` · v57 | Hỏi lại khi chỉ xác minh được một phần cách xưng hô |
| [#1019](https://github.com/thomasMinh1995/firstframe-ai/pull/1019) · [`7268a1e8`](https://github.com/thomasMinh1995/firstframe-ai/actions/runs/53154808841) | `36/2/7` · v57 | Ứng viên sau cập nhật tài liệu. Đối chứng với #1017 |

- [ ] **Khóa trước lượt đầu** · Đối chiếu ứng viên #1019 `7268a1e8` với #1017 `57e4ead3`. Ghi SHA thực chạy, hai image, [hai cờ tắt](#g0-backend-flags), provider, model, tham số, prompt và schema từng bước. Nếu chọn SHA mới hơn, rà phần thay đổi rồi xác minh lại. Giữ nguyên bản đã chọn suốt lô. Nếu bản phục vụ hoặc cấu hình đổi, dừng, giữ riêng dữ liệu và bắt đầu lại đủ sáu ca khi đủ điều kiện. Không trộn kết quả dù cùng v7.
- [ ] **Nháp** · Trên bản sao, dùng provider giả. Kiểm riêng v5 → v6, v6 → v5, v6 → v7 và v7 → v6. Khi nâng thẳng từ v5, kiểm thêm v5 ↔ v7. Mỗi chiều phải đọc đúng bản đã lưu, giữ nguyên ứng viên và trả `configuration_changed` khi nối khác cấu hình, trước mọi lượt gửi. Không ghi đè. Đối chứng bằng nháp đủ điều kiện cùng cấu hình, tiếp tục đúng bước và không lặp lượt.
- [ ] **Tách bằng chứng** · [Kiểm thử policy cũ](../../../backend/tests/test_gemini_outline_limit.py) thay một trường trong bản ghi. Chưa chứng minh chiều quay lui hoặc thay đồng thời Writer và policy. Ghi riêng SHA tạo, SHA đọc, hai cấu hình, kết quả đọc, lý do chặn và chênh lệch lượt gọi cho mỗi cặp.

**Phiếu kiểm nháp trên bản sao** · Với mỗi chiều, ghi hai SHA và phiên bản Writer tương ứng. Dùng mã bằng chứng đã lọc. Đo số lượt gửi tăng thêm từ lúc thử nối.

| Chiều thử | SHA tạo → SHA đọc | Đọc và giữ nguyên ứng viên | Kết quả nối mong đợi | Bằng chứng |
|---|---|---|---|---|
| v5 → v6 | Chưa ghi | Chưa kiểm | `configuration_changed`, 0 lượt | Chưa có |
| v6 → v5 | Chưa ghi | Chưa kiểm | `configuration_changed`, 0 lượt | Chưa có |
| v6 → v7 | Chưa ghi | Chưa kiểm | `configuration_changed`, 0 lượt | Chưa có |
| v7 → v6 | Chưa ghi | Chưa kiểm | `configuration_changed`, 0 lượt | Chưa có |
| Cùng cấu hình, nháp đủ điều kiện | Chưa ghi | Chưa kiểm | Nối đúng bước, không lặp yêu cầu đã hoàn tất | Chưa có |

<a id="g0-v7-cross-sha"></a>

### Nối nháp giữa các SHA cùng v7

Cả bốn bản dùng `36/2/7` và `screenplay-scene-v57-performance-range`. [Cấu hình lưu](../../../backend/app/application/draft_workflow.py) có mã băm tệp prompt và thông tin provider. [Điều kiện nối](../../../backend/app/application/draft_progress.py) so cấu hình và đích của ứng viên. SHA chỉ giúp truy vết. Cùng số phiên bản chưa đủ chứng minh cùng hành vi.

Dùng bản sao ngoại tuyến với provider giả, nháp đủ điều kiện nối và đích hợp lệ. Ở mỗi chiều, mở lại trước khi thử nối, kiểm đúng nội dung, ứng viên, bước dừng và 0 lượt gọi khi mở. So toàn bộ cấu hình lưu và cấu hình đích, gồm các mã băm. Chạy cả đối chứng cố ý đổi một trường.

- **Khác cấu hình** · Phải trả `configuration_changed`, tăng 0 lượt gọi và giữ nguyên nháp. Ghi riêng nếu gặp điều kiện chặn khác.
- **Trùng cấu hình** · Kiểm trên bản sao xem có nối đúng bước, chỉ gọi bước cần thiết, không lặp lượt hay ghi đè bản gốc. Đối chiếu quyết định với hành vi của từng bản bên dưới. Nếu ý nghĩa thay đổi hoặc chưa chứng minh an toàn, dừng bàn giao nháp để rà thủ công trước khi gửi thật. Ghi riêng quyết định của QA và phản hồi thực tế của hệ thống.

| SHA tạo → SHA đọc | Điểm cần đối chứng khi cấu hình trùng | Cấu hình · kết quả mở/nối · chênh lệch lượt gọi · mã bằng chứng |
|---|---|---|
| #1015 `6e60e478` → #1014 `e7649486` | Story Plan chỉ nhận người cha khi đủ căn cứ, đúng bộ phận của vật và một lần thử | Chưa đo |
| #1014 `e7649486` → #1015 `6e60e478` | Quay lui, so người, vật và số lần. Đánh dấu nếu mất căn cứ hoặc lặp hành động | Chưa đo |
| #1014 `e7649486` → #1017 `57e4ead3` | Critic giữ đúng thẻ và quyết định. Trường hợp đủ điều kiện hỏi lại vẫn là `uncertain`, không tính PASS | Chưa đo |
| #1017 `57e4ead3` → #1014 `e7649486` | Quay lui, giữ câu kết khóa và người nói. Không biến yêu cầu làm rõ thành duyệt hoặc đề xuất sửa | Chưa đo |
| #1017 `57e4ead3` → #1019 `7268a1e8` | Đối chứng chỉ đổi tài liệu. Cùng đầu vào và cấu hình phải giữ bước, quyết định và số lượt gọi như nối trên bản gốc | Chưa đo |

Ghi mã nháp đã lọc, SHA đầy đủ hai phía, khác biệt cấu hình, lý do chặn hoặc bước nối, số lượt trước và sau từng thao tác. Liên kết [đối chứng nội dung](#g0-behavior-v7). Kết quả 83/83 trên #1017 chưa bao phủ các chiều này.

<a id="g0-behavior-v7"></a>

### Đối chứng trước khi chấm #353, #725 và #356

| Công đoạn | Đối chiếu trên bản đã chọn | Dừng hoặc ghi chưa đạt khi |
|---|---|---|
| Story Plan · #1014 | Chỉ nhận đại từ thay người cha khi có cặp nhân vật rõ ràng, lời giới thiệu và hành động liền trước khớp. Đối chứng bằng đổi người, bộ phận hoặc số lần thử | Tự suy ra người hoặc bộ phận, lặp hành động, tự duyệt trường hợp mơ hồ |
| Dàn cảnh · #1012, #1015 | Kiểm đồng thuận trước khi nâng, đúng hai chủ thể, đặt trước khi buông, vật đứng vững, hướng và thứ tự. So chữ Việt trước khi giữ cảnh. Thay đoạn sai trong tối đa một lần sửa | Lặp lần chạm cuối, giữ chữ hỏng, đổi hành động hoặc thêm lượt sửa |
| Critic · #1012, #1015, #1017 | So đúng ID, nội dung thẻ và quyết định. Với mẫu VI có một câu khóa và một thẻ đủ chứng cứ một phần, chỉ hỏi trung lập khi cả hai đánh giá đều `uncertain` và yêu cầu xưng hô chung. Giữ phản hồi gốc, `passed=None`, đề xuất trống | Tính câu hỏi là PASS, cho sửa câu khóa, tự thêm lời đáp, chấp nhận sai nguồn hoặc công bố mã nội bộ. Chặn riêng các đối chứng này |
| Writer · #1012, #1015 | Giảm cử chỉ và lượt nhìn lặp, giữ phản ứng có chủ đích. Ghi riêng số giây thiếu và khoảng số câu gợi ý. Tính thời lượng trên nội dung thực giữ sau lọc, đối chiếu PDF | Cộng thời lượng đề xuất, câu bị loại hoặc cử chỉ đệm để đạt ngưỡng. Ghi riêng ước tính và đọc diễn có bấm giờ |

Ghi mã ca, mã tham chiếu đến bản gốc, nhãn, nội dung hiển thị đã lọc và điểm lệch đầu tiên. Giữ [ca 06](#g0-critic-995) và kiểm riêng cả trường hợp Critic đủ căn cứ. Chấm v1 và v1.1 trên cùng đầu ra. Áp dụng nguyên ngưỡng mục 4.

<a id="g0-repair-1003"></a>

### G0 · Phiếu chuyển v4 → v5 trước lô 4+2

Mốc lịch sử #1003–#998. Dùng [bảng phiên bản](#g0-versions) cho bản có #1012 trở đi.

Đọc [cấu hình nháp](../../../backend/app/application/draft_workflow.py) cùng [phiên bản Writer](../../../backend/app/application/screenplay_writing.py). Chính sách sửa và Writer có số phiên bản riêng. Ghi `outline_repair_policy` và `writer_prompt_version` từ cấu hình lượt mới kể cả khi các tệp prompt không đổi.

| Mốc mã nguồn | Chính sách · Writer | Cách sử dụng |
|---|---|---|
| #995 tại `bb5d6293` đến trước #1003 | `36/2/4` · v54 | Đối chiếu lịch sử, gồm [ca 06](#g0-critic-995). Giữ riêng bằng chứng từng SHA. |
| [#1003](../scene-slider-and-gestures/plan.md) tại `4323b273`, có trong #998 | `36/2/5` · `screenplay-scene-v55-solo-preparation` | Cần xác minh cả hai image, [hai cờ tắt](#g0-backend-flags), provider, model và prompt trên cùng bản phục vụ trước khi gửi. |
| Không rõ phiên bản, lệch image hoặc đổi cấu hình | Chưa đủ bằng chứng | Dừng ở ngoại tuyến. Giữ từng bản ghi và bắt đầu lô mới khi đủ điều kiện. Không ghép kết quả. |

- [ ] **Nháp và quay lui** · Trên bản sao với provider giả, thử nháp v4 trên v5 và v5 trên v4. Đọc được bản đã lưu, giữ nguyên ứng viên, chặn nối bằng `configuration_changed` trước khi gửi, không thêm lượt và không ghi đè. Đối chứng bằng nháp đủ điều kiện cùng cấu hình. [Test phiên bản cũ](../../../backend/tests/test_gemini_outline_limit.py) bao phủ v4 trên v5. Ghi bằng chứng chiều ngược riêng.
- [ ] **Ca 01 · #979** · Đối chiếu vật được kéo thử là con trượt, phân biệt động tác giữ quai hỗ trợ. Chấm thứ tự, cử chỉ đệm, nhịp, thời lượng và điểm dừng trên đầu ra mới. Giữ riêng hồi quy 60 ca của #991.
- [ ] **Critic · #356 và #969** · [#999](../critic-locked-dialogue/plan.md) tại `95ff2385` giữ lời cuối đã khóa và đòi căn cứ khi nhận xét xưng hô. Hai bản gốc phát lại vẫn vướng `invalid_quote` và `invalid_card`. Hai biến thể chung chung bị chặn với `unsafe_suggestion`. Ghi riêng kết quả chặn, lời thoại khôi phục, người nói, người nghe và nhận xét mới. Chưa kết luận đạt từ phát lại.
- [ ] **Semantic Review · #801** · [#1004](../semantic-pass-evidence/plan.md) tại `6eb05fb0` đổi schema, prompt và dấu xác minh. Khi thử riêng, kiểm nguồn cho từng PASS trước Writer, loại bản duyệt cũ và dừng khi thiếu căn cứ. Đo chặn nhầm, bỏ lọt, token và chi phí trên tập độc lập. Không bật trong lô G0.

Giữ [ca 06](#g0-critic-995), kiểm thứ tự của #725, chấm riêng v1 và v1.1. Chỉ mở lô mới sau khi xác nhận lịch không trùng và đủ 96 lượt miễn phí, tối đa 16 lượt mỗi ca kể cả retry. Giữ lô phục hồi 503 và thử Semantic Review tách khỏi sáu phim.

<a id="g0-repair-995"></a>

### Chuyển chính sách sửa dàn cảnh 3 → 4

Mốc lịch sử trước #1003. Với lượt mới xem [bảng chọn bản](#g0-versions).

[#995](https://github.com/thomasMinh1995/firstframe-ai/pull/995) đã vào dev tại `bb5d6293` sau `880021eb`. Mã nguồn dùng v4. Đối chiếu [staging](https://github.com/thomasMinh1995/firstframe-ai/actions/runs/53113198011) với các backend đang phục vụ. Ghi SHA thực triển khai và kiểm `outline_repair_policy` trên lượt mới. Không xác định phiên bản bằng số PR hoặc kết quả CI.

| Bản đang phục vụ | Quyết định trước khi gửi |
|---|---|
| #975, chưa có #995 | Mốc lịch sử `36/2/3` với `outline_repair_policy=3`. Nếu staging vẫn chạy v3, chưa bắt đầu lô v4. |
| Đang chuyển bản, hai image lệch, chưa rõ cờ hoặc cấu hình | Dừng ở kiểm ngoại tuyến. Không nối lô đang chạy. |
| Bản #995 trước #1003, đã triển khai và xác minh | Chỉ nhận `36/2/4` khi `outline_repair_policy=4`, hai chính sách đầu vẫn là 36 và 2, [hai cờ](#g0-backend-flags) đều tắt. Chạy lô mới khi mọi điều kiện #353 đều đạt. |

- [ ] Trên bản sao, giữ cùng nguồn, model và prompt. Nháp đủ điều kiện cùng phiên bản được tiếp tục. Nháp v3 trên v4 và v4 trên v3 phải đọc được, trả `configuration_changed` trước khi gửi, không ghi đè hoặc phát lại yêu cầu cũ. Kiểm cả chiều quay lui bằng provider giả.
- [ ] Khi đổi SHA hoặc cấu hình giữa lô, lưu riêng kết quả, không ghép lượt v3 và v4. Ghi phiên bản vào từng dòng chấm. Báo trước khi kiểm lại ca 06. Giữ trần 16 lượt mỗi ca, 96 lượt miễn phí cho cả lô và lịch riêng.

<a id="g0-critic-995"></a>

### Ca 06 · Bằng chứng và điều kiện chấm #995

Kiểm lại sáu tệp theo [#995](pr-17-body.md) tại `bb5d6293` đạt 115/115 ca tập trung. Kết quả phát lại dưới đây thuộc báo cáo của PR. Phát lại 16 bản ghi của ca 02, 04 và 06, loại 3 bản lệch khóa. Trong 13 bản khớp, chỉ ca 06 đổi kết quả, 11 bản giữ nguyên, một bản ca 04 vẫn thiếu căn cứ xưng hô. Trên ca 06, ghi riêng lỗi `invalid_quote` ở bản nền và câu hỏi hiển thị trên bản thử. Tách tập này khỏi 15 bản ghi của #972. Chưa có kết luận cho phản hồi mới của Gemini.

| Kiểm trên bản đã tích hợp | Điều kiện đạt |
|---|---|
| #356 · [Đoạn kế tiếp](#g0-critic-971-972) | Chỉ hỏi tác giả có giữ bước trung gian khi đề xuất lặp đúng hành động kế tiếp và hai thẻ khớp đủ yêu cầu gốc, đúng người, vị trí, thứ tự, trích dẫn và nhãn. Giữ một đích chính và phản hồi gốc. Không đề nghị lặp hành động, tự áp dụng hay tự chấm đạt. |
| Đối chứng | Sai người, sai vị trí, thiếu chứng cứ hoặc tác giả yêu cầu chuyển ngay thì chặn cách diễn giải trên. Trường hợp thực sự thiếu vẫn phải phát hiện. Ghi riêng nhãn, nghĩa, nguồn và nội dung hiển thị. |
| #725 · Thứ tự cảnh 1 | Kiểm lần thử → tác động của vật cản → điểm dừng. Chỉ sửa một lần, giữ cảnh 2 đã đạt. Thiếu hệ quả hoặc đảo thứ tự thì dừng trước Writer. Không dùng lại phản hồi nếu khóa yêu cầu đã đổi. |
| #353 · Toàn trình | Ghi riêng kết quả dàn cảnh, Critic, Writer và PDF trên cùng SHA. Ghi bước dừng đầu tiên. Đầu ra chưa sinh để trạng thái chưa chạy. Ca 06 riêng không thay lô 6/6. |

<a id="g0-backend-flags"></a>

### Xác minh hai cờ backend · Lô chính thức #353

**Thời điểm** · QA và người vận hành có quyền trên staging cùng kiểm trước ca đầu và sau ca cuối. Kiểm lại khi backend khởi động lại, thay container hoặc đổi bản. Không bật thử cờ, tạo lỗi 503, gọi model hay sửa dữ liệu để lấy bằng chứng.

**1. Xác định đúng backend.** Trên máy staging được phép, dùng nhãn của [dự án Compose](../../../deploy/staging/install.sh) và [dịch vụ backend](../../../compose.staging.yaml). Sau lệnh đầu, đặt `BACKEND_ID` trong phiên quản trị bằng ID cần kiểm. Chỉ dùng container có trạng thái `running`. Ghi ID image và đối chiếu nhãn revision với SHA đã chọn. Trong phiên đăng nhập, kiểm [GET /api/ai/status](../../../backend/app/api/routes/health.py) có `status=configured` và `release` khớp SHA đó. API này không trả hai cờ. Nếu có nhiều bản phục vụ, kiểm từng bản. Chưa xác định được bản nhận lưu lượng thì dừng.

```sh
docker ps --no-trunc --filter label=com.docker.compose.project=firstframe-staging --filter label=com.docker.compose.service=backend --format '{{.ID}}'
docker inspect --format '{{.Id}} {{.Image}} {{.State.StartedAt}} {{.State.Status}} {{.Path}} {{index .Config.Labels "org.opencontainers.image.revision"}}' "$BACKEND_ID"
```

**2. Đọc riêng hai cờ.** Chạy lệnh sau trên từng container đang chạy, không truyền biến ghi đè. Lệnh chỉ in trạng thái, không xuất giá trị lạ hoặc toàn bộ môi trường.

```sh
docker exec "$BACKEND_ID" sh -c '
case "${FIRSTFRAME_OUTLINE_SEMANTIC_REVIEW+x}:${FIRSTFRAME_OUTLINE_SEMANTIC_REVIEW-}" in
  :) echo "semantic=unset" ;;
  x:false) echo "semantic=false" ;;
  x:true) echo "semantic=true" ;;
  *) echo "semantic=unknown" ;;
esac
case "${FIRSTFRAME_DRAFT_AUTO_RETRY+x}:${FIRSTFRAME_DRAFT_AUTO_RETRY-}" in
  :) echo "retry=unset" ;;
  x:false) echo "retry=false" ;;
  x:true) echo "retry=true" ;;
  *) echo "retry=unknown" ;;
esac'
```

Lệnh đọc môi trường container trong tiến trình mới. Đối chiếu cách khởi động với [image staging](../../../deploy/staging/backend.Dockerfile) và [cách nạp cấu hình](../../../backend/app/runtime.py). Đối chiếu `.Path` với lệnh Uvicorn trực tiếp của bản này. Staging không nạp dotenv. Nếu tiến trình phục vụ có thể nhận cấu hình khác, cần xác nhận hai cờ tại tiến trình đó qua kênh vận hành được phép. Thiếu xác nhận thì giữ lô ở bước ngoại tuyến.

**3. Kết luận từng cờ.** Backend chỉ bật khi giá trị đúng bằng `true`. Với lô chuẩn, chấp nhận `unset` hoặc `false` cho từng cờ. `true` chặn lô. Nếu giá trị rỗng, sai kiểu chữ hoặc khác quy ước, ghi `unknown` và dừng để làm rõ. Lỗi lệnh, thiếu quyền hoặc thiếu một dòng cũng là chưa xác minh. Dùng hồ sơ QA đã lọc trên cùng bản để đối chiếu hành vi khi có. Không cần tạo lượt thật để kiểm cờ.

- **Rà yêu cầu** · Đối chiếu `FIRSTFRAME_OUTLINE_SEMANTIC_REVIEW` với [cấu hình lượt mới](../../../backend/app/application/draft_workflow.py). Khi tắt, không có `outline_semantic_review`. Ngay cả khi cờ bật, trường này còn phụ thuộc việc bộ rà soát có dùng Gemini hay không. [API tóm tắt](../../../backend/app/api/routes/draft_runs.py) loại `config`, nên không dùng phản hồi GET để kết luận cờ tắt.
- **Tự nối** · Đối chiếu `FIRSTFRAME_DRAFT_AUTO_RETRY` với [điều kiện tự nối](../../../backend/app/api/routes/draft_runs.py). Khi tắt, GET không có `auto_continue_at`. Trường này cũng vắng khi chưa gặp 503 đủ điều kiện, lượt bị chặn hoặc đã tự nối. Nếu chưa gặp 503 thật, ghi “chưa quan sát” cho hành vi. Giữ thử nghiệm phục hồi riêng.

**4. Ghi bằng chứng.** Ghi một dòng cho mỗi backend và mỗi lần kiểm. Hai cột `semantic` và `retry` nhận đúng trạng thái từ lệnh trên. Dùng mã đối chiếu nội bộ cho container và hồ sơ. Không đính kèm môi trường, khóa, bản thảo, phản hồi thô hay trace riêng.

| Thời điểm UTC · người kiểm | SHA · image · mã backend · lúc khởi động | semantic | retry | Đối chiếu · mã bằng chứng | Kết luận |
|---|---|---|---|---|---|
| Trước lô | Chưa ghi | Chưa xác minh | Chưa xác minh | Chưa ghi | Chưa mở lô |
| Sau lô | Chưa ghi | Chưa xác minh | Chưa xác minh | Chưa ghi | Chưa kết luận |

Chỉ qua bước kiểm cờ khi cả hai tắt trên mọi bản phục vụ và bằng chứng khớp. Nếu sai lệch hoặc không kiểm được, dừng trước lần gửi tiếp theo và giữ riêng kết quả. Khi đổi SHA, chính sách hoặc cờ, áp dụng quy tắc lô mới đủ sáu ca ở trên. Nếu phát hiện lệch sau lô, không chấm đạt. Vẫn cần đủ các điều kiện dịch vụ, lịch và quota của #353.

### Bằng chứng trước đợt kiểm này

[Lô 4abdf1d2](staging-4abdf1d2.md) dừng sau ca 01. Writer nối thành công sau HTTP 503 đầu tiên. Lỗi 503 thứ hai ở góp ý cảnh 2 khiến phần góp ý chưa đủ. Giữ PDF đúng phiên bản. Ca 02–06 chưa chạy.

**Tích hợp** — [#917](https://github.com/thomasMinh1995/firstframe-ai/pull/917) vào `dev` lúc 14:47 ngày 30/12/2026 (giờ Việt Nam) tại [031ec0d8](https://github.com/thomasMinh1995/firstframe-ai/commit/031ec0d840d37357f88bc561dbd0cb3b08111fea), sau #916. Nội dung bản tích hợp khớp bản PR `31d7c038`. Theo [kế hoạch của bản sửa](https://github.com/thomasMinh1995/firstframe-ai/blob/031ec0d840d37357f88bc561dbd0cb3b08111fea/docs/plans/ground-outline-and-plan-feedback/plan.md), G0 vẫn cần nghiệm thu riêng trên phiên bản thực chạy.

**Kết quả ngoại tuyến** — [Biên bản 31d7c038](readiness-31d7c038.md) ghi nhận 16/16 ca hồi quy đạt trên nền `e9fdc33c`. Phát lại ca phát triển 01 bằng phản hồi đã lưu, không gọi Gemini. Bản sửa giữ nguyên retry và hạn mức. Lỗi HTTP 503 vẫn là rủi ro dịch vụ riêng.

1. **Dàn cảnh** — Giữ được phương án hai cha con cùng kéo khi đúng người và thứ tự. Số phản hồi dùng khi phát lại giảm từ 4 xuống 2. Chưa đo lượt gọi thực tế. Tiếp tục kiểm người thực hiện, hành động và điểm dừng theo #725.
2. **#356 · Góp ý Story Plan** — Trường hợp `invalid_quote` chuyển thành câu hỏi cần làm rõ (`uncertain`). Không dùng ràng buộc xưng hô làm trích dẫn thoại hoặc yêu cầu tác giả thêm lời. Kiểm lại trên đầu ra mới.
3. **Bản sau #919** — [#919](https://github.com/thomasMinh1995/firstframe-ai/pull/919) đã vào [dev af167c68](https://github.com/thomasMinh1995/firstframe-ai/commit/af167c688114e2441702bf61f2a6d07a7cdf2957). [Báo cáo ngoại tuyến](https://github.com/thomasMinh1995/firstframe-ai/blob/af167c688114e2441702bf61f2a6d07a7cdf2957/docs/plans/verify-story-to-pdf-p0/pr-6-body.md) ghi nhận 118/118 ca kiểm kỹ thuật đạt. Khi phát lại, `gate-question` vẫn lệch nhãn trong nhóm mở rộng. Kiểm lại trên đầu ra mới. Chính sách cảnh tăng từ 32 lên 33. Giữ khả năng đọc nháp cũ, không nối lượt khác cấu hình.

4. **Bản sau [#922](https://github.com/thomasMinh1995/firstframe-ai/pull/922)** — Đã tích hợp tại [dev 0029bc3e](https://github.com/thomasMinh1995/firstframe-ai/commit/0029bc3e532f3104497fc58daa9cb39666d2f747). Theo [biên bản ngoại tuyến](https://github.com/thomasMinh1995/firstframe-ai/blob/0029bc3e532f3104497fc58daa9cb39666d2f747/docs/plans/verify-story-to-pdf-p0/pr-7-body.md), nhóm kiểm nguồn đạt 274/274. Phát lại bộ mở rộng khớp 3/4 nhãn, còn `gate-question`. Ca hai nguồn đúng là mô phỏng. Chưa xác nhận Gemini tự chọn đúng nguồn và diễn đạt đúng trên staging. Khóa yêu cầu Critic đã đổi, không nối phản hồi cũ vào lô mới.

<a id="case02-922"></a>

### Ca 02 riêng trên #922 · 22:10 ngày 30/12/2026 (giờ Việt Nam)

Hai image tại lượt kiểm cùng ở `0029bc3e`. Billing tắt. Đây là lượt riêng cho ca 02, không cộng vào lô sáu dự án. Đối chiếu số liệu QA cục bộ từ `metrics922.json`, `pdf-check.json`, `score.json` và `score11.json`. Giữ bản thảo, trace và phản hồi gốc ngoài Git.

| Phần | Kết quả | Kết luận |
|---|---|---|
| Kỹ thuật | 10/10 lượt khớp trace, 8 thành công và 2 lỗi 503. PDF khớp 12/12 khối. Thời lượng ước tính 128 giây. | Có bản xuất. Vẫn cần xác minh dịch vụ trước lô mới và đo thời lượng đọc diễn. |
| Liên tục | v1 trượt `2/action-2` từ Story Plan, tiếp tục lệch ở hai bản dàn cảnh, Writer và PDF. v1.1 đạt khi chấm lại cùng đầu ra. | Giữ kết luận trượt v1. Tách khỏi lỗi dẫn nguồn và lỗi dịch vụ. |
| Critic | HTTP 200 nhưng góp ý bị chặn do mã thẻ nội bộ (`invalid_card`). [#924](https://github.com/thomasMinh1995/firstframe-ai/pull/924) đã tích hợp sau lượt này. | Kiểm lại đúng hai trích dẫn, thứ tự, đích sửa và không lộ mã trên bản tích hợp. |

**Bằng chứng cho #356** — Theo [phát lại ngoại tuyến](https://github.com/thomasMinh1995/firstframe-ai/blob/65af498dee6cdd4028ca733929d0ec457f538b74/docs/plans/verify-story-to-pdf-p0/pr-8-body.md) của #924, 475/486 ca đạt trên nền và 486/486 sau sửa. Cả 528 biến thể hợp lệ dẫn đúng nguồn. Bộ kiểm chặn đủ 528 biến thể có mã lạ. Đối chiếu riêng với lượt sau triển khai bên dưới.

<a id="case02-924"></a>

### Ca 02 riêng trên #924 · 23:33 ngày 30/12/2026 (giờ Việt Nam)

[#924](https://github.com/thomasMinh1995/firstframe-ai/pull/924) đã vào [dev cb77229f](https://github.com/thomasMinh1995/firstframe-ai/commit/cb77229ff624d411cc32b0316650a6020bf9ba59). Checks, mobile và [staging #924](https://github.com/thomasMinh1995/firstframe-ai/actions/runs/52786362143/job/163389061417) thành công. Hai image ở lượt QA cùng SHA này, billing tắt. Đối chiếu số liệu tổng hợp từ `metrics924.json`, `pdf-check.json`, `score.json` và `score11.json`. Không đưa bản thảo, phản hồi gốc hoặc trace vào Git.

| Phần | Kết quả | Cần kiểm tiếp |
|---|---|---|
| Kỹ thuật | 9/9 lượt thành công và khớp trace, không có 429 hoặc 503. PDF 2 trang khớp 16/16 khối. Ước tính 134 giây. | Đo thời lượng đọc diễn riêng. Một lượt sạch lỗi dịch vụ chưa chứng minh ổn định cả lô. |
| Critic · #356 | Chưa hoàn tất. Bước `evidence` của bản 4 báo `invalid_quote`. Lần #922 là `invalid_card`. | Đối chiếu từng trích dẫn với đúng thẻ, phiên bản và thứ tự. Giữ chặn khi thiếu căn cứ. Chưa kết luận nguyên nhân hay đóng #356. |
| Liên tục · #353 | v1 vẫn trượt `2/action-2` từ Story Plan qua dàn cảnh đề xuất, dàn cảnh đã duyệt, Writer và PDF. Chấm lại v1.1 đạt. | Giữ v1 làm điều kiện nghiệm thu. Kiểm điểm lệch đầu tiên độc lập với lỗi Critic. |

### Đối chiếu sau [#925](https://github.com/thomasMinh1995/firstframe-ai/pull/925) · 31/12/2026

Bản `91f6fecb` đã vào dev. Checks, mobile và [staging #925](https://github.com/thomasMinh1995/firstframe-ai/actions/runs/52890651735/job/163742321620) thành công. Theo [báo cáo #925](https://github.com/thomasMinh1995/firstframe-ai/blob/91f6fecbdd9f89b7efc85bee040fd7c62892edde/docs/plans/verify-story-to-pdf-p0/pr-9-body.md#L16-L22), trước sửa có 6 ca trượt và 46 ca đạt, sau sửa đạt 52/52. Phát lại ngoại tuyến ca 02 của `cb77229f` bằng phản hồi gốc và bản chuẩn hóa đều khớp hai nguồn, thứ tự và nguyên văn. Bản lưu `0029bc3e` cũng đạt cả hai cách phát lại.

<a id="case02-925"></a>

### Ca 02 riêng trên #925 · 10:23 ngày 31/12/2026 (giờ Việt Nam)

Kiểm trên bản sao cách ly tại staging, SQLite tạm. Frontend, backend và hai image cùng SHA `91f6fecb` trước và sau lượt chạy. Giữ brief v1 và cấu hình Gemini Developer. Billing tắt. Đây là một ca chẩn đoán riêng của #353, không cộng vào lô nghiệm thu.

| Phần kiểm | Kết quả trên #925 | Việc cần xác minh |
|---|---|---|
| Critic · #356 | Lượt 3 trả HTTP 200. Kiểm dẫn chứng bản 4 tại `evidence` chặn `invalid_card`. Góp ý chưa hoàn tất. | Phát lại phản hồi gốc và bản chuẩn hóa. Kiểm nguồn, trích dẫn và thứ tự từng đích trước khi cho xem góp ý. |
| Liên tục · #725 và #353 | v1 đạt 8/9 mốc, thiếu `2/action-2` từ Story Plan qua dàn cảnh đề xuất, dàn cảnh đã duyệt, Writer và PDF. v1.1 đạt 11/11 khi chấm lại. | Đối chiếu hành động bị thiếu ở bước đầu tiên với brief. Chấm lại xuyên suốt bằng v1. Ghi v1.1 riêng, không đổi điểm v1. |
| Dịch vụ · #353 | 9/10 lượt HTTP 200, một 503 khi viết cảnh 2 ở lượt 7, không có 429. Chờ 65 giây, lượt 8 tiếp tục thành công từ điểm lưu. Khớp trace 10/10. | Kiểm không lặp cảnh hay ghi trùng khi tiếp tục. Lỗi 503 xảy ra sau khi Critic đã bị chặn. Kiểm lại dịch vụ trước lô mới. |
| Đầu ra | Hai cảnh, đúng 2/2 điểm dừng. PDF hai trang khớp 18/18 khối, thời lượng ước tính 148 giây. | Tách độ khớp bản xuất khỏi chất lượng nội dung. Đo đọc diễn riêng. |

**Đối chứng #356** — Giữ cố định từng phản hồi khi so `cb77229f` với `91f6fecb`. Phản hồi cũ có hai trích dẫn gắn nhãn, từ `invalid_quote` chuyển sang đúng hai nguồn trên #925. Phản hồi mới nêu ba mã thẻ, chỉ có một trích dẫn và `related_source=none`. Cả hai phiên bản cùng chặn `invalid_card`. Chưa có bằng chứng #925 gây lỗi này. Không suy ra các đích còn thiếu từ thứ tự mảng. Giữ chặn khi căn cứ chưa đủ, không hiển thị mã nội bộ hoặc tự sửa bản thảo.

**Bằng chứng** — Đối chiếu `report.md`, `metrics925.json`, `release.json`, `score.json`, `score11.json` và `pdf-check.json` của ca 02. Các số đếm dịch vụ loại lượt thăm dò. Giữ bản thảo, phản hồi gốc và trace ngoài Git. Chưa có lô sáu ca mới.

<a id="critic-three-sources"></a>

### Critic ba nguồn · 31/12/2026

[#927](https://github.com/thomasMinh1995/firstframe-ai/pull/927) đã vào [dev 877663b7](https://github.com/thomasMinh1995/firstframe-ai/commit/877663b7fee2ecc3439fffa426c013751f276ec7). Trên bản [a19d19e8](https://github.com/thomasMinh1995/firstframe-ai/blob/a19d19e8e788425d5c69e070abddc2ffd7069cb6/docs/plans/verify-story-to-pdf-p0/pr-10-body.md#L16-L23), [Mobile](https://github.com/thomasMinh1995/firstframe-ai/actions/runs/52896697354) và [Checks](https://github.com/thomasMinh1995/firstframe-ai/actions/runs/52896697333) đều đạt. Mobile và Checks trên dev đã đạt. Lượt [staging #927](https://github.com/thomasMinh1995/firstframe-ai/actions/runs/52897908428) thành công trên `877663b7`. Nền của nhánh `fix/critic-multiple-sources` là `91f6fecb`. Kết quả dưới đây lấy từ báo cáo kiểm ngoại tuyến của PR, không gọi Gemini hoặc chạy lại staging.

| Bản lưu ca 02 | Kết quả trên bản sửa |
|---|---|
| `0029bc3e` và `cb77229f` | Cả hai bản giữ đúng cặp nguồn khi phát lại phản hồi gốc và bản ghi chuẩn hóa. |
| `91f6fecb` | Trước sửa, cả hai dạng phản hồi bị chặn do `invalid_card`. Bản sửa xác minh được thẻ chính và hai thẻ ngữ cảnh, giữ đúng trích dẫn và thứ tự, không lộ mã trong góp ý. |

Đạt **77/77 kiểm thử** và **6/6 lượt phát lại** trên ba bản lưu, mỗi bản hai dạng dữ liệu. Đây không phải sáu dự án mới của #353. Chrome mở được góp ý từ cả ba thẻ ở 320, 390 và 1440 px mà không ghi dữ liệu. [U5](../muc-adaptive-guidance/plan.md#u5-critic) còn phải kiểm U5a giữ nháp ngoài nguồn khi quay lại và U5b hủy cả ba đích cũ ngay khi nháp đổi nguồn. Mực không thay đổi lịch tự lưu hay tạo thêm lượt ghi.

**Kiểm tiếp trên staging** — Lượt [staging #928](https://github.com/thomasMinh1995/firstframe-ai/actions/runs/52901226641) thành công trên `f67ebf25`. Xác minh lại cả hai image và khóa cùng SHA cho cả lô. Kiểm góp ý mới. Chỉ cho phép ba đích khi các thẻ khác nhau, cùng phần bản thảo và có căn cứ trong cùng quyết định. Nguồn chính phải khớp trích dẫn duy nhất và là đích sửa đầu tiên. Hai nguồn còn lại theo thứ tự đọc. Thử cả nguồn thiếu, trùng hoặc mơ hồ. Chặn điều hướng sai và ghi nhầm, giữ nguyên bản thảo, đề xuất và phản hồi gốc. Giữ #356 và #353 mở đến khi đủ bằng chứng. Vẫn chấm v1 độc lập.

<a id="critic-missing-source"></a>

### Critic thiếu nguồn phụ · 31/12/2026

[#929](https://github.com/thomasMinh1995/firstframe-ai/pull/929) đã vào [dev 07c3cb24](https://github.com/thomasMinh1995/firstframe-ai/commit/07c3cb24af6c42dcaadbf79a900f9a82fc5192cc). [Mobile](https://github.com/thomasMinh1995/firstframe-ai/actions/runs/52902846616) và [Checks](https://github.com/thomasMinh1995/firstframe-ai/actions/runs/52902846624) đều đạt trên bản PR `40af39b4`. Lượt [staging #929](https://github.com/thomasMinh1995/firstframe-ai/actions/runs/52903845910) thành công trên `07c3cb24`.

**Ca 02 trên `877663b7`** — Nhận xét nêu hai vị trí của hành động lặp nhưng dữ liệu có cấu trúc chỉ liên kết nguồn chính. Mã thẻ còn trong lời góp ý khiến bước kiểm tra chặn xuất bản với `invalid_card`. Ghi riêng với ca trên `91f6fecb` đã khai báo đủ ba nguồn và với lỗi dịch vụ 503.

**Phạm vi khôi phục** — Chỉ xét lượt rà toàn bộ Story Plan khi nhận xét và quyết định đều là `mismatch`. Nguồn chính phải khớp `draft_quote`. Hai vị trí được nêu phải cùng phần, đúng thứ tự và khớp duy nhất hai thẻ có hành động phù hợp với ràng buộc của tác giả và lý do trong nhận xét. FirstFrame bổ sung liên kết hiển thị đến đoạn trước và giữ đích sửa ở nguồn chính. Mực chỉ nhận đích đã xác minh.

**Theo [báo cáo 40af39b4](https://github.com/thomasMinh1995/firstframe-ai/blob/40af39b43305def217bc15e3320797883797ba39/docs/plans/verify-story-to-pdf-p0/pr-11-body.md#L16-L31)** — Trước sửa có 4 ca trượt trong 37 ca mới. Sau sửa đạt 37/37, tổng 114/114 khi gộp các bộ hồi quy. Đạt 8/8 lượt phát lại ngoại tuyến trên bốn bản lưu, mỗi bản gồm phản hồi gốc và bản chuẩn hóa. Số nguồn đúng lần lượt là 2, 2, 3, 2 trên `0029bc3e`, `cb77229f`, `91f6fecb`, `877663b7`. Không gọi Gemini. Giữ riêng kết quả này với lô sáu dự án mới.

**Mốc trước #931** — Lượt [staging #930](https://github.com/thomasMinh1995/firstframe-ai/actions/runs/52906525695) thành công trên `9af545cf`. #930 chỉ thay đổi nhập PDF và tài liệu. Xác nhận cả hai image cùng SHA có #929 trước khi thử đầu ra mới. Không ghép kết quả giữa các phiên bản. Kiểm lưu, mở lại và thứ tự nguồn. Thử trường hợp có hơn hai thẻ trùng hành động, khác phần, chỉ có lời thoại, câu hỏi hoặc dự định. Không tự nối khi thiếu căn cứ, không thay liên kết sẵn có, không lộ mã thẻ hoặc sửa phản hồi gốc, đề xuất hay bản thảo. Nếu gắn sai nguồn, dừng mở rộng, hoàn tác riêng thay đổi khi được phép và phát lại cả bốn bản lưu. Giữ #353, #356 và #725 mở.

<a id="critic-931"></a>
### Ca 04–06 · Đối chiếu sau [#931](https://github.com/thomasMinh1995/firstframe-ai/pull/931)

Bản `01d9188b` đã vào [dev 846e7872](https://github.com/thomasMinh1995/firstframe-ai/commit/846e78720889fe8e319b5fd80834cf88ae1237c7). [Checks](https://github.com/thomasMinh1995/firstframe-ai/actions/runs/52918314379) và [Mobile](https://github.com/thomasMinh1995/firstframe-ai/actions/runs/52918314374) đạt. Lượt [staging #931](https://github.com/thomasMinh1995/firstframe-ai/actions/runs/52918314361) trên `846e7872` đã thành công, gồm kiểm tra Compose, triển khai và kiểm tra HTTPS. Theo [báo cáo #931](https://github.com/thomasMinh1995/firstframe-ai/blob/846e78720889fe8e319b5fd80834cf88ae1237c7/docs/plans/verify-story-to-pdf-p0/pr-12-body.md#L11-L23), bộ kiểm chuyên biệt từ 31 đạt và 9 trượt lên 40/40 đạt. Bốn hồi quy ca 02 giữ lần lượt 2, 2, 3, 2 nguồn trên cả phản hồi gốc và bản chuẩn hóa.

| Ca phát lại | Điều đã xác minh | Phần cần kiểm lại |
|---|---|---|
| 04 | Nhận ra lời phối hợp. Critic giữ nhận xét chưa chắc chắn. | Tách chỉ dẫn dừng khỏi hành động, xác minh trạng thái vật trước khi buông. Dừng phát lại khi yêu cầu sửa thay đổi. |
| 05 | Nhận ra lời xin phép ở bản thứ hai. | Bản đầu thiếu yêu cầu. Bản sau vẫn chặn lời đồng ý sai thời điểm. |
| 06 | Bản đầu qua kiểm cục bộ. | Thiếu phản hồi `outline_cut_review`. Bản thứ hai vẫn có lỗi ký tự. Kiểm mã thẻ hợp lệ trỏ sai nội dung. |

Chỉ khôi phục nguồn hiển thị cho nhận xét tích cực khi câu trích khớp duy nhất và quyết định cùng lý do xác nhận. Khi mơ hồ, không đoán nguồn. Không sửa phản hồi gốc hoặc đổi đích sửa. Kiểm dàn cảnh mới, Writer và PDF trên cùng SHA. Không nối lượt từ chính sách cũ, không tính phát lại vào sáu dự án mới. Giữ #725, #356 và #353 mở.

**Sau [#932](https://github.com/thomasMinh1995/firstframe-ai/pull/932)** — [dev cdb03310](https://github.com/thomasMinh1995/firstframe-ai/commit/cdb033107b21cbccf2e0ec253fc9964b39dc8d5d) giữ nguyên backend của #931. Chốt lại SHA của cả hai image, cấu hình và trace trước khi chạy. Không ghép kết quả qua hai phiên bản.

**Sau #933** — [#933](https://github.com/thomasMinh1995/firstframe-ai/pull/933) đã vào [dev d108643b](https://github.com/thomasMinh1995/firstframe-ai/commit/d108643bc7684f35ce8d56cd3f0c4d18b8ffc8e2) (1/5). FirstFrame chỉ ghi thời điểm sớm nhất có thể thử lại khi Gemini Developer API trả 503 rõ ràng. Bước này chưa tự gửi lại. Tách lô [thử phục hồi 503](https://github.com/thomasMinh1995/firstframe-ai/blob/d108643bc7684f35ce8d56cd3f0c4d18b8ffc8e2/docs/plans/ai-reliability-recovery/plan.md#L58-L63) khỏi sáu ca #353. Nếu được duyệt thử tự nối, tắt thử lại ở trình chạy và đối soát từng lần gửi. Không ghép điểm hoặc dùng chung dự phòng 96 lượt. Giữ giới hạn và điều kiện dừng của #353. Xác minh lại hai image, cờ và trace trước lô mới.

**Sau #938** — Chuỗi [phục hồi 503](https://github.com/thomasMinh1995/firstframe-ai/blob/a28ed08c4f4a4ab9110e8fcb08dfc9e52bd24241/docs/plans/ai-reliability-recovery/plan.md#L58-L77) đã tích hợp đủ 5/5 bước qua [#933](https://github.com/thomasMinh1995/firstframe-ai/pull/933), [#935](https://github.com/thomasMinh1995/firstframe-ai/pull/935), [#936](https://github.com/thomasMinh1995/firstframe-ai/pull/936), [#937](https://github.com/thomasMinh1995/firstframe-ai/pull/937), [#938](https://github.com/thomasMinh1995/firstframe-ai/pull/938). Lượt [staging #938](https://github.com/thomasMinh1995/firstframe-ai/actions/runs/52932861506) đã thành công. Cờ `FIRSTFRAME_DRAFT_AUTO_RETRY` mặc định tắt. Đã đạt 8 ca PDF và 7 ca Chrome trong [kiểm thử cách ly](https://github.com/thomasMinh1995/firstframe-ai/blob/a28ed08c4f4a4ab9110e8fcb08dfc9e52bd24241/docs/testing/draft-503-recovery.md#L19-L40) với provider giả. Chưa có bằng chứng nghiệm thu Gemini thật. Giữ lô thử phục hồi riêng với sáu dự án G0 của #353, không cộng điểm hoặc dùng chung dự phòng 96 lượt.

**Thử riêng khi được phép** — Khi được phép bật thử, chỉ tab tạo bản nháp còn hiển thị được tự nối một lần sau 503 xác định. Tắt retry của trình chạy. Máy chủ kiểm quyền, phiên bản và hạn mức ngay khi nhận lệnh. Hai tab chỉ được khởi động một lượt xử lý. Mất phản hồi thì đọc lại trạng thái, không gửi lại POST. Dừng nếu gặp 429, không rõ kết quả, có nguy cơ gửi trùng, ghi đè, thiếu trace hoặc vượt ngân sách. Khi dừng, tắt cờ và nạp lại backend. Kiểm GET không còn `auto_continue_at`, từ chối POST tự động cũ, không có lần gửi mới sau 95 giây. Xác minh tiếp tục tay và xuất bản đã lưu. Nếu không gặp 503 thật, ghi chưa quan sát. Không chạy bù. Với #353 giữ cờ tự nối tắt, kiểm trace cho mọi lần gửi và giữ nguyên quy tắc dừng của lô.

### Điều kiện mở lại #353

- **Staging** — [#917 và #918](readiness-031ec0d8.md) bị chặn do thiếu khoảng 358 MiB. [Sau #919](readiness-af167c68.md) dung lượng đã phục hồi, còn 5,84 GiB tại lần đo. [staging #920](https://github.com/thomasMinh1995/firstframe-ai/actions/runs/52720594613/job/163165872674) thành công. Bộ QA ngoại tuyến đã đối chiếu cả `af167c68` và `45c5ccb7`. Quy trình [staging #922](https://github.com/thomasMinh1995/firstframe-ai/actions/runs/52728454670) và [staging #923](https://github.com/thomasMinh1995/firstframe-ai/actions/runs/52783396059/job/163378836126) đều thành công. Bản #924 và #925 đã tích hợp sửa đổi Critic và giữ nguyên phần nhập PDF. Chính sách 33 thuộc mốc cũ. Trước lô mới, đối chiếu hai image thực chạy, SHA, [chính sách theo bản triển khai](#g0-repair-975), [hai cờ backend](#g0-backend-flags), cấu hình, prompt, schema và đích trace.
- **Dịch vụ** — [Hai lượt thăm dò](gemini-probes-af167c68.md) đều trả 200, một lượt không đạt dẫn chứng. Monitoring có thêm 503 ngoài hai lượt. Ca 02 riêng trên #922 vẫn gặp hai lỗi 503. Lượt riêng trên #924 không lặp 503 nhưng còn lỗi dẫn chứng và v1. Trên #925, một lỗi 503 đã phục hồi. Chưa đủ điều kiện kết luận #353. Đối chiếu tín hiệu mới trên đúng model, lịch sử dụng chung, billing tắt và ≥ 96 lượt miễn phí còn lại. Không tự thăm dò thêm hoặc gộp kết quả vào sáu ca.
- **Lô mới** — Khi được phép, chạy sáu dự án mới trên cùng SHA theo [điều kiện G0](../feature-film-screenwriting/plan.md#g0). Không nối lô, chạy bù hay ghép điểm. Giữ #353, #725 và #356 mở đến khi đủ bằng chứng từng mục.

---

**Kế hoạch gốc ngày 29/12**

**Ưu tiên [#353](https://github.com/thomasMinh1995/firstframe-ai/issues/353) → [#725](https://github.com/thomasMinh1995/firstframe-ai/issues/725) → [#356](https://github.com/thomasMinh1995/firstframe-ai/issues/356).** Mở đầu bằng việc xác minh nguyên nhân từng ca ở #353. Kiểm hai phần có thể sửa trên dữ liệu đã lưu trước khi dành hạn mức cho một lô nghiệm thu mới. Quay lại #353 để quyết định trên cùng một phiên bản.

| Thứ tự | Công việc | Đầu ra quyết định bước tiếp theo | Dự toán công |
|---|---|---|---:|
| 1 | #353 · Rà hồ sơ và khả năng chạy lại | Bảng 6 ca, lỗi đầu tiên và bằng chứng còn thiếu | 0,5 ngày |
| 2 | #725 · Kiểm điều kiện giao Writer | Bảng trước/sau theo cảnh, ca hồi quy và bản sửa nếu cần | 1–2 ngày |
| 3 | #356 · Kiểm góp ý Story Plan | Hai lượt BK-07, bộ mở rộng và kiểm hợp đồng Gemini sau #869 | 0,5–1 ngày |
| 4 | #353 · Nghiệm thu chung | Sáu phiếu, kết quả riêng của từng issue và đề xuất phát hành | 0,5–1 ngày |

Dự toán cho một người, tổng 2,5–4,5 ngày công nếu có đủ dữ liệu và chỉ cần sửa cục bộ. Chưa tính thời gian chờ quyền chạy, hạn mức, CI, review hoặc một vòng sửa mới sau staging.

## 1. #353 · Xác định nguyên nhân và khóa cách đo

Đọc [biên bản ngày 28/12](staging.md) tại `ff3da33e`. [PR #869](https://github.com/thomasMinh1995/firstframe-ai/pull/869) đến sau đợt đó. Giữ riêng dữ liệu của [#849](https://github.com/thomasMinh1995/firstframe-ai/pull/849) và giữ [#385](https://github.com/thomasMinh1995/firstframe-ai/pull/385) ở dạng nháp. Không chạy bù hay cộng các đợt để đủ sáu phim.

| Ca | Bằng chứng đã có | Việc cần làm |
|---|---|---|
| 01 | PDF đúng 18/18 khối, 9/9 mốc, 141 giây ước tính. Góp ý chưa hoàn tất dù HTTP 200. | Đối chiếu lỗi `invalid_quote` với đúng thẻ và phiên bản. Giao #356 kiểm nhận xét xuất hiện trên giao diện. Giữ kết quả PDF riêng. |
| 02 | Dừng khi lập kế hoạch sau lỗi 503. | Kiểm số lần gửi và phục hồi qua trace. Chưa có căn cứ chấm nội dung. |
| 03 | Story Plan đạt 9/9 mốc. Dàn cảnh đầu bị chặn, lần duyệt tiếp gặp 429. | Chuyển bản bị chặn cho #725 để xét lý do. Tách lần tự sửa khỏi lỗi hết hạn mức. Chưa có PDF để chấm. |
| 04–06 | Chưa gửi yêu cầu. | Kiểm dữ liệu đầu vào và khả năng thu bằng chứng ngoại tuyến. Giữ nhãn chưa chạy. |

- [ ] Đối chiếu SHA, model, prompt, schema, phiên bản nguồn và dấu băm của từng bản lưu. Dùng 20/20 lượt gửi đã ghép trace, gồm cả 4 lỗi 503 và 1 lỗi 429, làm mốc kiểm hồ sơ cũ. Nếu thiếu gói riêng, ghi rõ phạm vi không phát lại được và tiếp tục bằng mẫu công khai.
- [ ] Khóa [đối chiếu nguồn lượt 25–26](../../evaluations/family-source-audit-25-26.md) và [kế hoạch 01–08](../family-scene-evidence/plan.md). Kiểm lại đầu ra #805–#808 về 58 mốc, phiên bản brief, nguồn qua các bước và người làm từng hành động. Tận dụng #809–#812 cho kiểm, ghép và tự sửa. Ghi riêng tiêu chí còn thiếu dù PR đã merge.
- [ ] Lập một dòng cho mỗi ca và công đoạn, gồm phiên bản, căn cứ, kết quả mong đợi, kết quả thực, bước lệch đầu tiên quan sát được, nguyên nhân, issue liên quan và điều kiện kiểm lại. Để nội dung gốc và mã trace trong kho QA riêng.

**Chuyển bước** khi mỗi ca có trạng thái rõ và đã tách lỗi dịch vụ khỏi lỗi nội dung. Thiếu quota chỉ chặn phần sinh mới. Không chờ đủ sáu PDF mới điều tra #725 hoặc #356.

## 2. #725 · Kiểm đúng hành động trước khi giao Writer

[Bảng phát lại gần nhất](replay.md) ghi nhận bộ sau #854 còn 3 cảnh sai lọt qua và 3 cảnh chưa xác minh. Đây là số đo bộ kiểm điểm dừng ở thời điểm đó. Cần đo lại trên nền hiện tại trước khi quy lỗi cho mã đang dùng.

1. **Tái hiện.** Phát lại đề xuất và bản bị chặn của lượt 25–26, các bộ #813, #827, #852, sau #854 và ca 03 nếu có hồ sơ. So cùng đầu vào trên bản nền và ứng viên. Dừng phát lại chuỗi khi đầu vào, prompt hoặc schema đã khác. Ghi riêng số cảnh sai lọt, cảnh đúng bị chặn và cảnh chưa rõ. Tách chặn do chữ hỏng khỏi chặn đúng lỗi hành động.
2. **Khoanh vùng.** Theo một hành động từ câu nguồn qua `assess_sequence` trong [scene_sequence.py](../../../backend/app/application/scene_sequence.py) và `outline_cut_problem` trong [outline_cuts.py](../../../backend/app/application/outline_cuts.py). Kiểm ai làm, làm gì, vật nào, hướng, số lần, đồng thời hay trước sau, trạng thái khi vào và thời điểm chạm mốc lần đầu.
3. **Kiểm phản ví dụ.** Với Bát canh, phân biệt đưa về phía người nhận, đặt xuống và buông. Với Chậu húng, bắt trường hợp vượt ngưỡng sớm rồi quay lại. Thêm mẫu độc lập có chủ thể ngầm sau cử chỉ, hai người phối hợp, đổi vai, sai vật, dự định, phủ định, làm lại, đảo bước, sai người nói và kể tiếp sau câu kết. Giữ cách viết gộp khi đủ căn cứ.
4. **Chỉ sửa lỗi tái hiện được.** Dùng chung quyết định ở đề xuất, bản tự sửa, cảnh giữ, bản ghép, lúc giao Writer và bản viết. Chỉ giữ `PASS` trên đúng nguồn. Với `FAIL`, chỉ rõ cảnh và căn cứ trong tối đa một lần tự sửa cho cả dàn cảnh. Với `UNCERTAIN`, dùng lượt xác minh hiện có của #801 hoặc chờ xác nhận. Kiểm lại điểm nối khi cảnh trước thay đổi, bảo toàn ID và nội dung cảnh đúng theo #802–#803.
5. **Đánh giá lại.** Bảo toàn lời gốc đúng người, đúng chỗ, không lặp thành cả hành động và thoại. Không thêm quy tắc theo phim, không dùng đáp án QA làm luật chặn hay tăng số lần gọi mặc định. Khi mốc v1 không có căn cứ trong brief, ghi chênh lệch v1.1 và giữ nguyên điểm v1.

**Đủ điều kiện kiểm chung** khi giữ 12/12 mẫu đúng và loại 32/32 mẫu sai của #704, các lỗi xác định đã tái hiện đều có kiểm thử đạt và không có hồi quy mới chưa giải thích. Liệt kê riêng mọi cảnh chưa rõ, không cho qua Writer khi thiếu bằng chứng bắt buộc. Nếu còn lỗi, tiếp tục kiểm #356 độc lập và hoãn nghiệm thu chung. Chỉ đề nghị đóng #725 sau khi kiểm sáu dàn cảnh mới với Writer và PDF tương ứng.

## 3. #356 · Xác minh Critic sau #869

[Kết quả #869](../ground-critic-in-story-cards/plan.md) cho thấy ca 01 cũ khớp 2/6 trích dẫn. Mô phỏng ID hợp lệ và nhận xét sạch khôi phục được 6/6. Ca 03 giữ 5/5. Chưa có số đo Gemini chọn đúng thẻ và hiểu đúng lựa chọn tác giả trên bản này.

- [ ] Phát lại BK-07 chính và xác nhận với phản hồi Qwen đã lưu. Mỗi lượt cần 7/7 nhãn và 7/7 nội dung hiển thị đúng. Kiểm cả nhận xét, thẻ đề xuất và nguồn trước/sau. Ghi rõ khi chỉ dùng lại phản hồi vì chỉ dẫn đã thay đổi.
- [ ] Với `reveal`, giữ bí mật và chỉ đề nghị bỏ phần làm lộ đáp án, nhãn `mismatch`. Với `permission-absent`, chi tiết được phép thêm vẫn tùy chọn, nhãn `aligned`. Báo nhóm mở rộng riêng, kiểm `gate-question` từng ra `uncertain` thay vì `aligned` khiến nhóm đạt 3/4. Không ép trả lời hay thêm thoại.
- [ ] Kiểm Gemini bằng phản hồi giả theo schema mới. Chỉ cho phép thẻ model được thấy trên đúng phiên bản. Thử ID ngoài danh sách, hai thẻ trùng chữ, sai thẻ chính, nguồn cũ, nhận xét còn dấu che và nội dung trái ý tác giả. Dữ liệu sai phải bị chặn, không ghi đè góp ý tốt hay nháp. Kiểm cả tạo nháp, góp ý riêng, streaming và khôi phục checkpoint.

<a id="g0-critic-971-972"></a>

### Hai ca bổ sung cho #356 · 01/01/2027

Đối chiếu [kết quả theo từng SHA](../feature-film-screenwriting/acceptance.md#g0-critic-evidence) trước khi chấm. Dùng bản gốc và bản đối chứng cùng nguồn, chỉ thay đổi chi tiết cần kiểm.

| Ca kiểm | Đối chứng phải giữ | Điều kiện không đạt |
|---|---|---|
| [Ca 01 · #971](../story-address-evidence/plan.md) | Khi nhân vật im lặng, thử có và không có ngoặc trích dẫn. Lời người khác không chứng minh nhân vật đã dùng sai cách gọi. Vẫn cho rà khi tác giả bắt buộc nói hoặc đúng người đã nói trái quy ước. | Ép thêm thoại chỉ vì thiếu từ xưng hô, gán nhầm người nói, hoặc bỏ qua vi phạm có bằng chứng. |
| [Ca 06 · #972](pr-16-body.md) | So thẻ chính với đoạn kế tiếp cùng phiên bản. Một bản đã có đúng người, vật và hành động ở đoạn sau, một bản thực sự thiếu. Kiểm cả yêu cầu có chỉ định vị trí hoặc thứ tự bắt buộc. | Báo thiếu hoặc đề nghị lặp hành động đã đủ và đúng chỗ. Ngược lại, bỏ qua hành động thiếu, sai người hoặc sai thứ tự cũng trượt. |

- [ ] **Ca 01** · Kiểm nguồn trước nhận định. Hai phản hồi gốc vẫn bị chặn vì `invalid_quote`. Hai biến thể bỏ ngoặc phải bị chặn vì `invalid_decision`. Ghi “chưa hoàn tất” nếu góp ý bị chặn. Giữ [#969](https://github.com/thomasMinh1995/firstframe-ai/issues/969) mở tới khi có đánh giá độc lập trên dữ liệu chưa dùng để sửa.
- [ ] **Ca 06** · Với #995, kiểm thêm [đối chứng và thứ tự cảnh 1](#g0-critic-995). Đối chiếu nhận xét và lý do với đúng mã cùng toàn văn thẻ chính. Chỉ thay nhãn hiển thị khi đủ căn cứ. Giữ phản hồi gốc, trích dẫn, một đích sửa và quyền duyệt của tác giả. Không tự áp dụng. Sai mã, thiếu trích dẫn hoặc dùng thẻ phụ thay thẻ chính vẫn phải chặn.
- [ ] **Phân xử** · Ghi yêu cầu gốc, vị trí liên quan và lý do phân xử trong hồ sơ QA riêng. Nếu thiếu ngữ cảnh để kết luận, ghi chưa đủ bằng chứng. Hết `invalid_card` chỉ xác nhận phần hiển thị. Ca 06 còn chờ xác minh nhận định về hành động ở đoạn kế tiếp. Tách các biến thể đối chứng khỏi sáu phim thật.
- [ ] Trong lô #353, chấm từng phản hồi Gemini mới theo bốn cột riêng gồm đúng ID và phiên bản, đúng ý nghĩa, đúng nhãn, đúng góp ý thực sự hiển thị. Đối chiếu số lượt gửi, giữ một lần gửi mỗi đánh giá và không tự gọi lại Critic. Nếu thiếu phản hồi, báo số ca quan sát được trên tổng số dự kiến.

**Phiếu chấm đầu ra mới** · Mỗi phản hồi một dòng, ghi SHA và mã bằng chứng đã lọc. Chấm từng cột là đạt, trượt, bị chặn hoặc chưa chạy. Không lấy điểm từ bản phát lại điền vào phiếu này.

| Ca · SHA · mã bằng chứng | ID và phiên bản | Ý nghĩa | Nhãn | Góp ý hiển thị | Cần phân xử |
|---|---|---|---|---|---|
| 01 · Chưa ghi | Chưa chạy | Chưa chạy | Chưa chạy | Chưa chạy | Ai nói, có bắt buộc nói không? |
| 06 · Chưa ghi | Chưa chạy | Chưa chạy | Chưa chạy | Chưa chạy | Đoạn kế tiếp đã đáp ứng đúng yêu cầu chưa? |

**Đề nghị nghiệm thu** khi hai lượt BK-07 đạt, các nhận xét công bố đều có nguồn đúng và tôn trọng lựa chọn tác giả, có bằng chứng Gemini mới cho đường đã sửa. Đề xuất giữ mở nếu còn nhận xét sai, thiếu ca cần kiểm hoặc còn lỗi hiển thị. Không lấy tỷ lệ khôi phục nguyên văn thay cho độ đúng về nghĩa.

<a id="g0-batch"></a>

## 4. #353 · Một lô nghiệm thu chung

### Trước khi gửi

Hoàn tất [phiếu chọn SHA](#g0-candidate), [kiểm nháp khác phiên bản](#g0-versions), [kiểm nháp cùng v7](#g0-v7-cross-sha) và [đối chứng hành vi](#g0-behavior-v7) trên bản đã chọn. Giữ bước này ở ngoại tuyến khi chưa có lịch riêng và đủ quyền.

1. Chạy thử đủ cả sáu ca ngoại tuyến với provider giả, kiểm checksum 4 brief công khai và 2 ca hồi quy A/B riêng. Chỉ gửi các trường brief được phép. Không dùng A/B để sửa prompt hoặc luật. Giữ nguyên niêm phong hai mẫu độc lập #367.
2. Khi có quyền chạy mới, chốt SHA `dev` đã triển khai, kiểm SHA runtime, image, cấu hình, model, tham số sinh, prompt, schema, đích Langfuse và nơi lưu hồ sơ. Dùng Gemini Developer `gemini-3.5-flash-lite`, billing tắt, 180 giây/yêu cầu. Lưu [phiếu hai cờ backend](#g0-backend-flags) trước khi gửi. Xác minh lại các mốc này sau lô.
3. Dự phòng đủ **96 lượt miễn phí** trước khi bắt đầu, trần 16 lần gửi mỗi ca gồm retry. Tránh trùng lịch với tác vụ khác dùng chung quota, kiểm lại số còn trước từng ca. Nếu không đủ dự phòng cho các ca còn lại thì dừng. Ước tính 150–300 nghìn token và 20–35 phút nếu dịch vụ ổn định theo các kế hoạch trước. Chi phí thực tế và quota hiện tại chưa xác minh.

### Trong khi chạy

- Sáu dự án mới, một lượt mỗi brief, không góp ý tay. Lưu riêng từng đề xuất, lỗi, lần sửa, cảnh giữ, bản ghép, kết quả Critic, bản duyệt, Writer trước/sau lọc, PDF, thời gian, token và trace. Kiểm gói bằng chứng sau mỗi ca để phát hiện mất dữ liệu sớm.
- Tách tối đa một lần tự sửa nội dung dàn cảnh khỏi phục hồi dịch vụ. Chỉ nối cùng lượt nếu xác định an toàn, tối đa một lần mỗi ca cho lỗi tạm thời theo biên bản cũ. Dừng khi hết quota ngày, lỗi lặp (kể cả HTTP 503 hoặc 429 cùng mã lần hai trong lô), SHA đổi, mất trace, nguy cơ gửi trùng hoặc ghi sai nguồn. Không thử lại khi trạng thái chưa rõ.
- Giữ kết quả dở dang. Không chạy bù, thay bằng lần tốt nhất hoặc gộp số qua SHA. Nếu lỗi chung còn tồn tại, lưu bằng chứng đã lọc, khoanh vùng và lập dự toán riêng trước đợt mới.

### Quyết định sau khi chạy

| Phần | Điều kiện đối chiếu |
|---|---|
| Kỹ thuật | 6/6 PDF mở được, đúng phiên bản Writer đã chọn, khớp nội dung và thứ tự từng khối. Langfuse khớp 100% lần gửi gồm lỗi và retry. |
| Liền mạch | 6/6 qua toàn luồng v1, 58/58 mốc và 13/13 điểm dừng. Riêng A/B đạt 5/5 tại từng tầng dàn cảnh áp dụng, Writer và PDF. |
| Thời lượng và thoại | 6/6 trong 120–180 giây sau lọc, không lặp thoại. Tách ước tính khỏi đọc diễn có bấm giờ và ghi rõ phần chưa đo. |
| Chất lượng | Chấm riêng mở–thân–kết, chuyển biến quan hệ, thoại hoặc khoảng lặng, câu kết và nhịp. Dẫn khối cụ thể và ghi người chấm. Không lấy điểm kể chuyện bù một mốc trượt. |
| Critic | Dùng phiếu ở mục 3, gồm [xưng hô và hành động ở đoạn liền kề](#g0-critic-971-972). Kiểm [câu hỏi chưa đủ căn cứ](#g0-behavior-v7) riêng. PDF đạt vẫn có thể đi kèm góp ý lỗi. |

Dùng [v1](../../evaluations/screenplay-quality-rubric-v1/README.md) và [v1.1](../../evaluations/screenplay-quality-rubric-v1-1/README.md) trên cùng đầu ra. Tách kết quả theo phiên bản, đối chiếu lượt 26 và lô 28/12 từng phần có bằng chứng. Báo số đạt, trượt, bị chặn và chưa chạy sao cho tổng bằng sáu ở từng nhóm. Ghi số lần gửi, token, độ trễ, chi phí và đơn vị khi có chứng từ. Chưa đủ dữ liệu thì giữ mở issue tương ứng và chưa đề xuất phát hành.

## 5. Chia PR và kiểm thử khi triển khai

Các nhánh dưới đây là dự kiến vào `dev`. Chốt SHA thật từ `origin/dev` trước từng PR. Chỉ mở PR sửa khi có lỗi tái hiện. Nếu chỉ cần báo cáo, gộp bằng chứng đã lọc vào PR tài liệu cuối.

| Nhánh | Phạm vi | Dự toán dòng thêm và xóa |
|---|---|---:|
| `fix/verify-scene-action-state` | Refs #725, #353 · Người thực hiện, trạng thái vật và thứ tự | 220–400 |
| `fix/recheck-scene-handoff` | Refs #725, #353 · Chỉ khi còn sai khác giữa bản ghép và lúc giao Writer | 150–320 |
| `fix/verify-critic-card-meaning` | Refs #356 · Chỉ sửa lỗi nguồn, nhãn hoặc đề xuất còn tái hiện sau #869 | 150–350 |
| `docs/report-family-p0-acceptance` | Refs #353, #725, #356 · Báo cáo cả khi lô dừng sớm | 100–240 |

Tối đa 499 dòng mỗi PR kể cả test và tài liệu. Với PR phụ thuộc, chờ PR trước squash vào dev và xác minh SHA mới. Trước mỗi thay đổi hành vi, chạy ca hồi quy mới trên nền để xác nhận đỏ đúng lỗi. Sau sửa, chạy lại cùng lệnh cho xanh, rồi kiểm các nhóm bên dưới. Báo cáo thuần đo và tài liệu kiểm số liệu, liên kết và dữ liệu riêng, không áp dụng đỏ/xanh.

Trong checkout cách ly, tắt dotenv, xác minh SQLite tạm, không dùng `.env` của repo. Từ `backend/`, dùng provider giả cho các nhóm sau.

```sh
# 353
python -m pytest -q tests/test_golden_run_evidence*.py tests/test_metric_v1*.py tests/test_staging_qa_pack.py tests/test_print_review.py tests/test_screenplay_pdf.py
# 725
python -m pytest -q tests/test_action_order_and_scene_dialogue.py tests/test_outline_action_sequence.py tests/test_motion_at_cut.py tests/test_scene_evidence.py tests/test_outline_integrity.py tests/test_linked_motion.py tests/test_outline_cut_handoff.py tests/test_targeted_outline_repair.py tests/test_writer_action_sequence.py
# 356
python -m pytest -q tests/test_critic_*.py tests/test_story_plan_review_contract.py tests/test_completed_critic_failures.py
```

Chạy hồi quy backend bị ảnh hưởng, kiểm thủ công diff và CI trên đúng head. Từ `frontend/`, kiểm cả hai khổ 320 và 390 px với fixture QA.

```sh
pnpm typecheck && pnpm lint && pnpm test && pnpm build && git diff --check
pnpm run test:browser:screenplay-mobile
```

**Khôi phục.** Nếu chặn nhầm bản đúng, đổi nguồn, ghi đè góp ý hoặc tăng số lần gọi, dừng đưa bản sửa vào sử dụng. Giữ bản đang viết và biên nhận. Nếu đã triển khai, đề xuất hoàn tác phần gây lỗi bằng PR riêng theo quyền được giao. Kiểm lại ca gây lỗi, ID và nội dung bản nháp, nguồn góp ý, số lần gửi và PDF trên bản khôi phục. Không sửa hồ sơ cũ hoặc khôi phục đè dữ liệu chung.

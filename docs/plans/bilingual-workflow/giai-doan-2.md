# Giai đoạn 2 · Ngôn ngữ sáng tác cho AI và bản xuất

[Quay về kế hoạch](plan.md) · [Giao diện và quy ước chạy kiểm thử](giai-doan-1.md) · base `dev` · nền lập kế hoạch `e4187829c2fea9c6d5f6162dd32c66195cb7ef18`.

Nền thực hiện sau [#578](https://github.com/thomasMinh1995/firstframe-ai/pull/578) là `a1ef091bb54e399771ed373ef36d02b207cdbe0f`. Kết quả từng thay đổi được ghi ở thân PR liên kết trong bảng.

**Mục tiêu** là mọi phần ứng dụng viết mới theo tiếng tác giả chọn. Có thể gửi ý tưởng bằng tiếng Việt, nhận khung và viết cảnh bằng tiếng Anh trong giao diện tiếng Việt. Một câu thoại tiếng Việt tác giả đã chốt vẫn được giữ nguyên. Giao diện chỉ báo trạng thái và giải thích cách xử lý.

## 1. Chốt ngôn ngữ ở đâu

| Nơi bắt đầu | Dữ liệu để xác định đích | Khi lưu hoặc mở lại |
| --- | --- | --- |
| `/api/generate` | `idea` và `response_language` của chính yêu cầu | Cùng đích qua làm rõ, khung và đánh giá, không cần dự án. |
| Làm rõ, hỏi thêm, tạo khung, góp ý khung | Dự án đang lưu ở đúng revision. Auto theo `project.idea`. | Lưu đích với kết quả mới. Hỏi thêm giữ câu cũ, chỉ câu mới dùng tiếng mới. Khung tạm và nhận xét cùng đích, khác trạng thái thành công. |
| Gợi ý danh sách, thêm, phát triển, dàn dựng | Lựa chọn của dự án khi bắt đầu. Auto theo `source_outline.source.context.idea` của bản dàn cảnh được dùng. | Lưu trên đề xuất, dùng lại trong mọi bước sửa của cùng đề xuất. Không sửa `source_outline` để chuyển tiếng. |
| Viết cảnh, sửa khối, sửa riêng thoại, góp ý cảnh | Lựa chọn của dự án khi bắt đầu. Auto theo `source_screenplay.source_outline.source.context.idea`. | Lưu đích cùng ID yêu cầu, nguồn, phạm vi và câu trích. Trường mục tiêu thuộc lần tạo và không đổi khi xem lại. |
| Nháp tự động | Chốt một lần từ bản Chất liệu lúc `create_run`. | Gắn đích vào run và truyền qua mọi bước kể cả chờ trả lời, sửa nguyên liệu trong phạm vi cho phép, phục hồi và đánh giá. Không đọc lại thiết lập dự án giữa lượt. |
| Bản kịch bản và PDF | Bản kịch bản đang đọc, kể cả bản lịch sử, có thể chứa hai thứ tiếng. | `writing_language` là tiếng đích của phiên bản. `document_language` thuộc lần chọn. Thay UI không ảnh hưởng cả hai. |

### Thay đổi dữ liệu và tương thích

- Máy chủ là nơi duy nhất quyết định đích. Tách `resolve_writing_target` trả mã `vi` / `en` khỏi hàm chuyển mã sang từ khoá prompt hiện có. Trường hợp không chắc giữ `LanguageSelectionRequired`. Không gọi AI để nhận diện. Dùng bộ nhận diện hiện tại cho **đầu vào**, không tái sử dụng ngưỡng này làm tiêu chuẩn chất lượng đầu ra.
- Đề xuất trả thêm thông tin chỉ đọc, chẳng hạn `writing_targets` gồm `project`, `outline` và `screenplay` với giá trị `vi`, `en` hoặc `null` cho nguồn không có hoặc chưa đủ căn cứ. UI phân biệt hai trường hợp bằng sự tồn tại của nguồn. Tính khi trả lời API. Loại trường này khỏi dữ liệu lưu, bộ dữ liệu xuất, phép so sánh nội dung và mã băm. Không thêm một yêu cầu đọc sau mỗi lần gõ. Khi lựa chọn chưa lưu chỉ hiển thị “Đang lưu lựa chọn”, không dự đoán lại bằng logic riêng ở frontend.
- `ProjectUpdate` tiếp tục nhận `response_language` như hiện tại, không cho client gán đích của AI. Pydantic và TypeScript chấp nhận dữ liệu cũ thiếu metadata, kiểm enum khi có. Chỉ lưu thông tin đã chốt vào kết quả mới cần tái hiện. Kiểm cả kết quả bình thường và checkpoint trong `isProject`, `checkpointSourceMatches`, luồng NDJSON và khi phát lại yêu cầu.
- Bảo toàn [content_key và kiểm nguồn](../../../backend/app/api/schemas/projects.py) của dự án cũ. Giá trị `auto` vốn có thể vắng trong khoá. Không đưa đích suy ra động vào `ReviewedContent`. Giữ cơ chế lưu phiên bản khi đổi `response_language`. Không biến đổi một lần đổi UI thành một thay đổi dự án. Khi chỉ khác tiếng, tiếp tục cho so sánh nguồn, không buộc tạo dàn cảnh trống.
- Bổ sung `writing_language` cho kịch bản mới khi bắt đầu viết và nhận bản nháp. Khi nhận đề xuất sửa văn bản dùng đích của chính đề xuất. Khi lưu sửa tay thực sự dùng lựa chọn đã lưu cùng lần sửa, auto theo ý tưởng của nguồn kịch bản. Nếu chưa rõ thì giữ tiếng đã biết trước đó, cho phép soạn tay. Giữ giá trị qua lưu trữ lịch sử và khôi phục. Không suy lại khi người viết chỉ thay tên dự án, UI hay lựa chọn sáng tác.
- Với bản cũ, mở và lưu lại không tự điền các trường đang thiếu. Đối chiếu `screenplay_content`, `sameReviewScript`, `source_key` và khoá ảnh trước và sau. Loại metadata chỉ để hiển thị khỏi phép so sánh nội dung thuần. Kiểm riêng sự trùng khớp đích và nguồn khi nhận kết quả. Thử mở dữ liệu mới bằng bản phục hồi trước khi cho phép phiên bản cũ ghi.
- [Cấu hình lượt nháp](../../../backend/app/application/draft_workflow.py) băm các tệp prompt. Nâng prompt có thể chặn tiếp tục lượt cũ. Kiểm phiên bản cấu hình trước mỗi lượt. Nếu không thể phát lại đúng, báo `configuration_changed`, giữ bản đã có và cho chủ động tạo lượt mới. Không sửa hash cũ để vượt kiểm tra. Với run cũ không có đích, chỉ khôi phục từ nguồn ban đầu khi xác minh được cùng cấu hình. Không đoán từ UI hay nhận dạng lại trên dự án mới.
- PDF mới in nhãn theo đích của **phiên bản**, không có cơ chế dịch câu chữ. Kiểm `Target duration`, `Thời lượng mục tiêu`, tên tệp bản có ảnh và ghi chú ảnh không khả dụng. Với lần chọn cũ, tải ID cũ dùng cách in cũ, kể cả nhãn auto. Không tự chọn lại khi chỉ đổi tiếng. Mọi so sánh byte phải giữ cố định dữ liệu ảnh, phông và phiên bản bộ xuất.

### Trường hợp cần thống nhất giữa UI và API

1. **VI → EN sau khi đã có cảnh.** Dàn cảnh gốc lưu VI. Tác giả chọn EN, bản nháp và PDF cũ giữ nguyên. Sau xác nhận lưu, yêu cầu viết một đoạn lấy đúng ý đồ, dàn cảnh và lời thoại gốc, chỉ đặt đích mới là EN. Xem trước tiếng Anh. “Quay lại” giữ bản cũ. Chỉ “Dùng phương án và lưu” tạo bản kịch bản mới với đoạn đã chọn. Nhãn PDF mới theo phiên bản mới.
2. **Auto khi mở nguồn lịch sử.** Ý tưởng hiện tại tiếng Việt, kịch bản lưu cùng ý tưởng tiếng Anh. UI ghi rõ Auto theo ý tưởng của bản nguồn cho thao tác cảnh, dự báo EN. Hành động Làm rõ trên dự án hiện tại dự báo VI. Chọn tay ghi đè trên cả hai cho lần tiếp theo.
3. **Mất mạng hoặc hai thẻ.** Thẻ A đang sinh đề xuất VI, thẻ B lưu EN. Kết quả VI nếu đã lưu vẫn thuộc nguồn cũ. Lưu với revision cũ trả xung đột hoặc giữ kết quả trong lịch sử theo API hiện có. Không áp dụng vào bản EN. Xem trạng thái theo ID trước khi cho gửi lại. Thử cả tình huống đổi ngược lại và đổi nội dung sau xem trước.
4. **Sai tiếng hoặc hết hạn.** Nếu không rõ đầu vào, hiển thị lỗi tiếng giao diện và đưa focus tới bộ chọn sáng tác, giữ nguyên văn bản. Nếu mô hình trả sai rõ, cho xem lý do và thử lại có chủ đích. Lỗi sau checkpoint không làm mất khung. Nháp đã hoàn tất phần chữ nhưng thiếu góp ý được ghi đúng là thiếu góp ý. Hết hạn, bị từ chối, thiếu quyền và sai tiếng có hướng xử lý riêng.

## 2. Công việc và phụ thuộc

Mỗi số mở mẫu PR có phạm vi tệp, kiểm thử trước và sau. Tất cả vào `dev`. Số đi kèm mỗi phạm vi chỉ tới issue trên GitHub. Dự toán gồm cả test và tài liệu. PR 28 cập nhật liên kết trong `plan.md`, tài liệu này và mẫu 28–44.

| PR | Phạm vi issue | Nhánh → dev | Sau | Tổng dự kiến |
| --- | --- | --- | --- | ---: |
| [28](pr-28-body.md) | [#580](https://github.com/thomasMinh1995/firstframe-ai/issues/580) · Chốt kịch bản thử nghiệm và tiêu chí phát hành | `docs/writing-language-evaluation` | 01, 27 | 415 |
| [29](pr-29-body.md) | [#581](https://github.com/thomasMinh1995/firstframe-ai/issues/581) · Tái hiện lỗi và đo phiên bản nền | `feat/writing-language-baseline` | 28 | 430 |
| [30](pr-30-body.md) | [#582](https://github.com/thomasMinh1995/firstframe-ai/issues/582) · Xác định và lưu đích của lượt mới | `feat/resolve-writing-language` | 29 | 440 |
| [31](pr-31-body.md) | [#583](https://github.com/thomasMinh1995/firstframe-ai/issues/583) · Dùng lựa chọn mới khi viết từ nguồn cũ | `fix/current-writing-target` | 30 | 470 |
| [32](pr-32-body.md) | [#584](https://github.com/thomasMinh1995/firstframe-ai/issues/584) · Giữ tiếng của nháp khi tạm dừng hoặc tiếp tục | `fix/draft-run-writing-target` | 30, 31 | 435 |
| [33](pr-33-body.md) | [#585](https://github.com/thomasMinh1995/firstframe-ai/issues/585) · Cho tác giả biết tiếng trước khi yêu cầu AI | `feat/writing-target-preview` | 09, 18, 21, 31, 32 | 415 |
| [34](pr-34-body.md) | [#586](https://github.com/thomasMinh1995/firstframe-ai/issues/586) · Phát hiện đầu ra sai tiếng và giữ bản gốc | `feat/generated-language-checks` | 29, 30, 33 | 460 |
| [35](pr-35-body.md) | [#587](https://github.com/thomasMinh1995/firstframe-ai/issues/587) · Làm rõ và lập khung theo đích, giữ chi tiết nguồn | `fix/bilingual-mentor-planner` | 30, 34 | 475 |
| [36](pr-36-body.md) | [#588](https://github.com/thomasMinh1995/firstframe-ai/issues/588) · Chẩn đoán và sửa góp ý khung truyện | `fix/bilingual-plan-feedback` | 29, 34, 35 | 465 |
| [37](pr-37-body.md) | [#589](https://github.com/thomasMinh1995/firstframe-ai/issues/589) · Dàn cảnh và gợi ý dàn dựng hai chiều | `fix/bilingual-scene-development` | 31, 34, 35 | 455 |
| [38](pr-38-body.md) | [#590](https://github.com/thomasMinh1995/firstframe-ai/issues/590) · Viết và sửa đúng tiếng trong từng phạm vi | `fix/bilingual-scene-writer` | 31, 34, 37 | 470 |
| [39](pr-39-body.md) | [#591](https://github.com/thomasMinh1995/firstframe-ai/issues/591) · Giữ vai, đồ vật và trình tự hành động | `fix/bilingual-scene-continuity` | 35, 37, 38 | 460 |
| [40](pr-40-body.md) | [#592](https://github.com/thomasMinh1995/firstframe-ai/issues/592) · Góp ý cảnh và phương án sửa có căn cứ | `fix/bilingual-scene-review` | 34, 36, 38 | 420 |
| [41](pr-41-body.md) | [#593](https://github.com/thomasMinh1995/firstframe-ai/issues/593) · Cố định ngôn ngữ ở bản xuất PDF | `fix/frozen-screenplay-pdf-language` | 23, 30–33, 38 | 460 |
| [42](pr-42-body.md) | [#594](https://github.com/thomasMinh1995/firstframe-ai/issues/594) · Khôi phục an toàn khi đầu ra sai tiếng | `fix/writing-language-recovery` | 32–41 | 420 |
| [43](pr-43-body.md) | [#595](https://github.com/thomasMinh1995/firstframe-ai/issues/595) · Tự động hoá kiểm tra chéo hai ngôn ngữ | `feat/bilingual-workflow-regression` | 27, 29, 42 | 465 |
| [44](pr-44-body.md) | [#596](https://github.com/thomasMinh1995/firstframe-ai/issues/596) · Đánh giá mô hình và quyết định phát hành | `docs/bilingual-release-evidence` | 28–43 | 405 |
| [45](pr-45-body.md) | [#627](https://github.com/thomasMinh1995/firstframe-ai/issues/627) · Giữ nguyên câu thoại đã khoá khi đo hành trình | `fix/bilingual-benchmark-dialogue` | 44 | 165 |

**Bổ sung khi nghiệm thu.** Ở bản chốt `6a77b56`, công cụ có thể chọn nhầm câu đã khoá nếu mô hình thêm tên người nói hoặc đổi dấu câu. Bước 44 đánh dấu riêng các lượt bị ảnh hưởng và giữ nguyên mẫu số. Bước 45 sửa công cụ cho lần đo sau, kiểm lại cách chọn trên dữ liệu đã lưu và giữ nguyên kết quả lịch sử.

## 3. Điều kiện đưa nội dung AI ra cho tác giả

### Từ yêu cầu đến kết quả

1. Xác nhận dữ liệu đã lưu, nguồn và đích trước khi cấp lượt gọi. Giữ ranh giới quyền, hạn mức, ngân sách ngữ cảnh và cách ghi nhận hiện hành. Kiểm không phát sinh lượt dịch trung gian. Gửi đích ở cùng vị trí cho mọi cấu hình, cả prompt mặc định, prompt riêng Qwen, ghi đè thử nghiệm và đường tạo tự động.
2. Tách ngôn ngữ **dữ liệu nguồn** khỏi ngôn ngữ **văn bản mới**. Quy tắc hiểu ràng buộc tiếng Việt như `_vietnamese_author`, `story_turns`, `outline_cuts` hoặc quy tắc quan hệ gia đình phải xét bằng chứng ở nguồn. Không mất ràng buộc chỉ vì đích là tiếng Anh. Không áp xưng hô mẫu tiếng Việt lên thoại Anh. Ưu tiên tên gọi tác giả đã cho. Với nguồn trộn, quy tắc thiếu căn cứ phải bỏ qua thay vì tự suy ra vai.
3. Kiểm JSON, kiểu dữ liệu, ID và căn cứ trước. Lấy đúng trường phát sinh mới sau khi ghép kết quả. Không đưa tên khoá JSON, ID, lựa chọn cũ, khối ngoài phạm vi, `expected` của bản sửa, nội dung chứng cứ hoặc nhãn giao diện vào bộ kiểm ngôn ngữ. Chỉ miễn kiểm lời trích khi khớp nguồn. Câu mẫu do AI sáng tác dù có ngoặc kép vẫn phải đúng đích.
4. Giữ kiểm hệ chữ trong [Writer](../../../backend/app/application/screenplay_writing.py). Bổ sung phân loại riêng cho hai tiếng cùng chữ Latin. Đánh giá từng đoạn đủ dài và tổng các đoạn ngắn cùng loại, tách hành động khỏi thoại. Chuẩn hoá Unicode chỉ trên bản để so. Với tên riêng, thuật ngữ, câu thoại ngoại ngữ được tác giả chỉ định hoặc trích dẫn, kiểm nguyên văn và phạm vi trước khi miễn. Không coi cả đoạn là ngoại lệ chỉ vì chứa một tên.
5. Hiệu chỉnh ngưỡng bằng mẫu phát triển, đóng băng trước khi chạy bộ giữ kín. Ghi rõ tín hiệu, độ dài tối thiểu và số ca báo nhầm. Không dùng riêng dấu tiếng Việt hoặc số ký tự ASCII để kết luận. Ngôn ngữ và độ trung thành về ý nghĩa được đánh giá độc lập.

| Kết quả | Hành động | Điều cần quan sát |
| --- | --- | --- |
| Khớp | Qua các kiểm cấu trúc, ý đồ và nguồn hiện hành mới cho xem trước hoặc lưu đúng bước. | Đúng tiếng chưa đủ để xác nhận vai, nghĩa, tiến trình và chất lượng thoại. |
| Sai rõ | Mã đề xuất `generated_language_mismatch` kèm bước, đích và loại trường. Không đặt đề xuất ở trạng thái sẵn sàng. | Giữ nguyên bản tác giả, nguồn và checkpoint trước. Không thử lại hay chuyển model ngầm. |
| Chưa đủ căn cứ | Ví dụ tên phim, “OK”, “Mẹ ơi!” hoặc câu rất ngắn. Đánh giá cùng ngữ cảnh nếu có, giữ quyền xem và sửa khi không rõ. | Không báo đã xác nhận đúng tiếng khi chưa đủ bằng chứng. Tách số liệu chưa rõ và cho đọc thủ công khi nghiệm thu. |
| Sai nghĩa dù đúng tiếng | Kiểm quyết định và quan hệ có bằng chứng. Lỗi có thể chứng minh thì giữ lại để xử lý. Phần không thể xác minh phải qua so sánh nội dung. | Không tự viết lại lời tác giả. Không đưa tên Huy, vải hay đáp án thử nghiệm vào mã xử lý hoặc prompt chung. |

### Phân biệt các lỗi góp ý

- Tái hiện `critic_status=failed` với hai đầu vào ở B0. Ghi bước cuối cùng thành công và phân loại từ ngoại lệ gốc tại nơi phát sinh, không đoán từ ngôn ngữ đầu vào. Phân biệt cấu hình, quota, timeout, kết quả JSON, sai card, sai decision, trích dẫn không khớp, đề xuất thiếu căn cứ, sai tiếng và chưa rõ. Báo cáo nguyên nhân chưa rõ nếu không tái hiện được.
- Kiểm [review có dẫn chứng](../../../backend/app/application/revision_review.py), [góp ý cảnh](../../../backend/app/application/screenplay_review.py), [lưu trước khi góp ý](../../../backend/tests/test_plan_recovery.py) và [góp ý phụ thất bại](../../../backend/tests/test_completed_critic_failures.py). Bản hợp lệ không có vấn đề khác với lần gọi thất bại. Không bỏ kiểm căn cứ hoặc biến lỗi thành kết quả rỗng để đạt chỉ tiêu.
- So hai đường góp ý khung ngay sau tạo và sau khi sửa. Nhận xét, tác động, ví dụ sửa mới theo tiếng sáng tác. Tên mục, nguyên văn câu hỏi và lời trích giữ nguyên. Trình bày dấu hiệu có sẵn từ `PRESENTATION` theo tiếng đã chốt lúc tạo, nhãn giao diện theo người xem hiện tại.

## 4. Ma trận kiểm tra

### Hợp đồng tự động với provider giả

Lặp mọi dòng dưới với hai giao diện. Ý tưởng VI và EN đều chạy cả ba lựa chọn, tạo 12 tổ hợp. Hai loại đầu vào bổ sung với auto thêm 4 ca, tổng 16. Thử thêm lựa chọn tay với mẫu mơ hồ để xác nhận khôi phục.

| Ý tưởng | Lựa chọn sáng tác | Đích qua luồng thủ công và tự động | Số lượt phụ vì UI |
| --- | --- | --- | ---: |
| VI | auto | VI | 0 |
| VI | vi | VI | 0 |
| VI | en | EN | 0 |
| EN | auto | EN | 0 |
| EN | vi | VI | 0 |
| EN | en | EN | 0 |
| “AI” | auto | Cần chọn tay trước khi gọi | 0 |
| “Mẹ muốn về. She waits for her son.” | auto | Cần chọn tay trước khi gọi | 0 |

- Với mỗi cặp giao diện, cố định cùng snapshot và kết quả provider. So đích, prompt, schema, ý tưởng, nguồn, thứ tự hành động, ID và số lượt sau khi loại giá trị ngẫu nhiên hợp lệ. Thay đổi chỉ ngôn ngữ giao diện phải cho dữ liệu sáng tác giống nhau. Thử qua cả HTTP thường và NDJSON. Đối chiếu cả `/analyze` và `/clarify` vì Workspace dùng đường hỏi tiếp.
- Sau khi nhập ý tưởng, đổi tiếng trong lúc tự lưu và sau phản hồi muộn. Kiểm bảng câu hỏi 0/1/3, câu để ngỏ, lỗi 409, 422, 429, 503, timeout, stream bị ngắt trước và sau checkpoint. Không có lần lưu hoặc lời gọi phát sinh do chuyển giao diện. Khi đổi tiếng sáng tác, cho phép tự lưu bình thường.
- Tạo nguồn và phiên bản bằng VI rồi đổi sang EN và ngược lại. Thử trả lại auto, đổi dự án, mở thẻ khác, sửa thoại, hoàn tác trước nhận, nhận có kiểm phiên bản, khôi phục lịch sử, chuyển cảnh khi chờ, tiếp tục run và nhận candidate. Kiểm `feedback_is_current`, `applicable_*`, `current_screenplay_review_ids`, `source_key` và ID yêu cầu lặp.
- Thử bản cũ không có trường mới, auto vắng trong khoá, bản ghi hỏng loại dữ liệu, client cũ bỏ qua lựa chọn, client giả mạo metadata. GET không ghi lại. Dữ liệu lịch sử và hash nguồn vẫn khớp. PDF bản chọn cũ trước và sau nâng cấp có cùng SHA-256 với cùng bộ ảnh và môi trường. Trích văn bản và xem trực quan PDF chữ, PDF có ảnh, nhãn khi thiếu ảnh, chữ Đ, dấu tổ hợp, dấu nháy, thoại dài và hai tiếng cùng cảnh.

### B0 · Đo trước khi thay đổi hành vi

1. Ghi SHA, model và phiên bản, mã băm prompt, bộ ngưỡng, provider, tham số, mức giới hạn lượt, cấu hình thời lượng, ngôn ngữ đầu vào, lựa chọn, đích hiệu lực và đường thực thi. Dùng SQLite riêng cho mỗi đợt. Không đọc file môi trường hoặc dự án người dùng. Cố định seed khi cấu hình hỗ trợ và ghi rõ khi không có seed.
2. Tái hiện đúng điều kiện lần thử trước với Ollama `qwen2.5:3b`. Dùng hai đoạn ý tưởng Việt và Anh trong [README](../../../README.md), chọn `en` từ đầu, không thêm giới hạn, không tự điền câu trả lời. Chạy `/analyze`, `/plan`, tạo dàn cảnh thủ công một cảnh bếp, mở kịch bản rồi yêu cầu viết cảnh. Không sửa khung để có kết quả đẹp hơn. Dù góp ý khung trượt, ghi riêng trạng thái và kiểm phần viết nếu khung vẫn hợp lệ.
3. Dùng nguyên cặp VI gồm **Bếp**, **Huy, Mẹ**, “Huy đặt vải lên bàn. Mẹ thấy vết hằn trên tay cậu và kéo ghế lại gần.” và yêu cầu “Mẹ mời Huy ngồi ăn vải cùng.” Cặp EN gồm **Kitchen**, **Huy, Mother**, “Huy sets the lychees on the table. His mother notices the marks on his hands and pulls up a chair.” và “Mother invites Huy to sit down and share the lychees.”
4. Chụp kết quả trước, ghi nhận sai khác so với lần thử 17/12. Sau đó dùng các cặp tương đương về nghĩa cho bộ đánh giá chính. Hai đoạn README có khác biệt diễn đạt nên không dùng riêng hai lượt này để kết luận nguyên nhân. Giữ tệp chuẩn độc lập với prompt và không đưa đáp án vào đầu vào mô hình.
5. Tách ba kiểu chạy. CI mô phỏng kiểm hợp đồng. Phát lại kiểm logic trên đầu ra đã có. Lượt thật mới cho biết mô hình sinh gì với prompt mới. Ghi riêng kết quả phát lại và nội dung sinh mới. Chạy thật trên mô hình đích đã được phép sử dụng với giới hạn lượt đặt trước, không tự bật dịch vụ trả phí hay chuyển nhà cung cấp.
6. Ngoài hai lượt chẩn đoán trên, chạy **32 lượt nền cho mỗi cấu hình mô hình** theo cùng phân bổ và cách chấm của G2. Khoá bộ mẫu, lưu mã băm và tách kết quả H1–H4 khỏi người chỉnh prompt cho tới khi chốt bản nghiệm thu. Lưu đầu ra thô ngoài Git. Nếu không đủ ngân sách, ghi rõ phần thiếu và chưa kết luận về mức cải thiện của cấu hình đó.

### Cấu hình và ngân sách đã chốt

- Dùng duy nhất Ollama trên máy cục bộ, `qwen2.5:3b` có mã `357c53fb659c5076de1d65ccb0b397446227b71a42be9d1603d46168015c9e4b`. Ngữ cảnh 16.384 token, nhiệt độ 0,3, giữ các ngoại lệ 0 của provider, không đặt seed. Không gửi mẫu sang dịch vụ khác.
- Mỗi hành trình tối đa 32 lần gọi, tối đa 180 giây mỗi lần hoặc ít hơn theo chính sách của bước. Không tự gửi lại. Hai lượt chẩn đoán và ba đợt đủ 32 hành trình có trần tổng cộng 3.136 lần gọi. Đếm số thực gọi và ghi rõ bước dừng.
- Lưu dữ liệu thô, bằng chứng từng bước và cơ sở dữ liệu thử ngoài repo. Chốt mã băm đầu vào và phiếu đọc trước B0. Không dùng đầu ra H1–H4 để điều chỉnh prompt hoặc ngưỡng. Nếu phát hiện lỗi công cụ đo thì tách lượt chưa hợp lệ, không nhập kết quả từ hai cấu hình thành một đợt.
- Đo nội dung trên mô hình nêu trên. Các cấu hình khác chỉ được xác nhận về hợp đồng nếu vượt kiểm thử giả lập. G2 là điều kiện mở rộng AI. G1 và khả năng mở, sửa, tải lại bản cũ vẫn phải hoạt động độc lập.

### Bộ mẫu đọc nội dung

[Bộ mẫu và phiếu đọc](../../evaluations/writing-language/cases.json) đã chốt trước B0. SHA-256 `c7d1731cd4d054309d6ae934ce8d88e6ff18127d172a188bd2f53da725a2f651`. Chỉ chuyển trường `vi` hoặc `en` tương ứng làm ý tưởng. Trường `check` dùng riêng để chấm sau khi sinh. Với H1, bỏ qua bước sửa riêng thoại. Các lượt thủ công chọn gợi ý dàn cảnh theo thứ tự nhận được và viết từng cảnh. Sau khi có bản viết, sửa một lượt thoại không bị khoá rồi góp ý lại nếu có thoại phù hợp.

| ID | Cặp ý tưởng và nguồn | Tiêu chí riêng |
| --- | --- | --- |
| L1 | [Vải đầu mùa](../../../README.md) · hai bản tương đương về hành động | Quả vải là lychees. Huy mua, dắt xe, đặt vải một lần. Mẹ thấy vết hằn trên tay Huy và kéo ghế. Mẹ mời con, không đảo vai. |
| L2 | Cảnh mẹ và con gái với vé tàu trong [bộ nhiều cảnh](../../evaluations/qa01-new-briefs-qwen7b-2026-10-30/cases.json) | Đặt vé trước khi nhận. Giữ xưng hô có căn cứ và quyết định còn mở. Không suy ra con đã lên tàu. |
| L3 | Mara và Owen trong [kết quả ba cảnh](../../evaluations/qa01-new-briefs-final-review-2026-10-30/README.md) | Dù viết theo chiều nào, ô chỉ đổi chủ một lần, cửa vẫn đóng và chưa quyết định ra đi. Dùng ý tưởng nguồn, không gửi cảnh mẫu đã có làm đáp án. |
| L4 | [Bản thảo trộn ngôn ngữ](../../../demo/evaluations/feedback-language-mixed-drafts-2026-10-21.jsonl) · tên riêng, thuật ngữ và lời trích | Giữ VinUni, lab coach, build phase và câu trích đã chỉ định. Nhận xét và câu sửa **mới** theo đích. Không buộc kết đóng. |
| H1–H4 | Bốn cặp mới chưa dùng chỉnh prompt, khác nhân vật và đồ vật L1–L4 | Một cảnh im lặng, một lời gọi theo vai, một điều cấm có phủ định và một lời thoại cố ý đổi tiếng. Chốt bản nguồn và đáp án đọc trước khi chạy. |

**Cách chuẩn bị dữ liệu.** Giữ nguyên các mẫu cũ để kiểm hồi quy riêng. Tạo cặp VI và EN tương đương, giữ cùng sự kiện, ràng buộc, tên và phạm vi. Với L3, lấy [ý tưởng gốc](../../evaluations/qa01-new-briefs-qwen7b-2026-10-30/cases.json) và tách yêu cầu bắt buộc viết tiếng Anh khỏi bản dùng để đo bốn hướng. Chỉ trường `response_language` đặt đích. L4 gốc chỉ kiểm góp ý. Soạn thêm cặp ý tưởng cho quy trình tạo nháp, chỉ đưa thuật ngữ và câu buộc phải giữ vào nguồn. Không gửi lời giải, kết quả góp ý cũ hay phiếu chấm vào prompt.

**Quy trình chấm.** Chốt trước bước bắt buộc của từng mẫu, hành động không được lặp, lời trích, quan hệ và điều cấm. Người đọc đối chiếu từng đầu ra với phiếu, đánh dấu đạt, lỗi hoặc chưa đủ căn cứ và ghi dẫn chứng. H1 yêu cầu im lặng nên kiểm không tự thêm lời, bỏ bước sửa thoại theo thiết kế. Với ca có thoại, kiểm cả sửa riêng lời thoại và góp ý lại sau khi nhận sửa. Chỉ tính bước áp dụng cho đúng mẫu.

### G2 · Điều kiện nghiệm thu đề xuất

- **Kỹ thuật.** 16/16 tổ hợp đúng đích hoặc dừng chọn tay như thiết kế, có cả nháp tự động và thao tác thủ công. Không có ghi hoặc gọi AI phát sinh do UI, không đổi nguồn, ghi đè tác giả, sai bản xuất, tự nhận hay lặp lượt không rõ. Toàn bộ hồi quy VI và phần G1 vẫn đạt. Không bỏ bộ kiểm cũ để nâng điểm.
- **Nội dung.** Mỗi mô hình định công bố chạy 8 cặp × 4 hướng VI→VI, VI→EN, EN→VI, EN→EN, tổng 32 lượt cho một đợt. Dùng chọn tay để đo từng hướng. Ở mỗi hướng, L1/L2/H1/H2 dùng hành trình tác giả có bước gợi ý và viết cảnh, L3/L4/H3/H4 dùng nháp tự động. Không trộn chỉ số giữa cấu hình, đợt hoặc mô hình. Ghi số lần gọi thực tế và chi phí nếu có. Một lượt là một hành trình, có thể gồm nhiều lần gọi mô hình.
- **Cách tính.** Một lượt đạt khi có đầu ra cần thiết, đúng đích ở mọi bước, giữ được các điều bắt buộc trong phiếu đọc và không đổi nội dung ngoài phạm vi. Với góp ý, nhận kết quả hợp lệ có hoặc không có phát hiện. Nếu thiếu đầu ra bắt buộc, phải chặn do sai tiếng, lỗi mạng hoặc không hoàn tất thì lượt đó chưa đạt. Không loại ca hỏng khỏi mẫu số. Ghi riêng tỷ lệ hoàn thành, đúng tiếng, giữ nghĩa, lỗi góp ý và tỷ lệ báo nhầm với mẫu số cụ thể.
- **Mức mở thử.** Đề xuất ít nhất 7/8 lượt đạt ở **từng hướng**, trong đó ít nhất 3/4 lượt giữ kín và 3/4 lượt mỗi đường thực hiện. Không chấp nhận sai tiếng rõ lọt qua dưới dạng hợp lệ, mất trích dẫn đã khoá, đảo vai đã chốt, làm ngược điều cấm hoặc sai bản. L1 phải qua cả hai hướng có đích Anh. Với kết quả sai chưa chặn được, giữ trạng thái thử nghiệm cho cấu hình đó, ghi lỗi và lặp lại toàn bộ đợt sau sửa. Không suy tỷ lệ chất lượng chung từ cỡ mẫu này.
- **Kiểm lại sau thay đổi.** Trước khi mở rộng, chạy lại cùng số ca với cấu hình đã chốt. Nếu phải chỉnh theo mẫu giữ kín, thay bằng mẫu mới cùng chủ đề cho lượt xác nhận. Dự trù 96 hành trình mỗi cấu hình cho ba đợt đo nền, mở thử và xác nhận, cộng hai lượt chẩn đoán Qwen ban đầu. So với B0 về số lần gọi, độ trễ từng bước, thông lượng, tỷ lệ sai và chất lượng tiếng Việt. Tránh cải thiện bằng cách thêm cuộc gọi ẩn. Công bố đúng phạm vi đã kiểm.
- **Bằng chứng.** Báo cáo từng ca có ID ẩn danh, SHA, ngôn ngữ, bước, loại nguồn, phiên bản prompt, kết quả thực, lỗi, trạng thái checkpoint, số lượt và nhận xét cụ thể. Ghi rõ phiếu do người đọc hay công cụ đánh giá lập. Không tuyên bố đã có độc giả độc lập nếu chưa có. Chỉ dùng dữ liệu mẫu được phép lưu, loại bỏ mã truy cập, thông tin tài khoản và dữ liệu không cần thiết.

## 5. Phát hành và quay lui

1. Triển khai khả năng đọc tương thích và mã lỗi trước. Kiểm cả client cũ với API mới lẫn giao diện mới với API cũ. Khi chưa có trường dự báo, ghi “Chưa xác định” và giữ luồng hiện có. Không suy tiếng từ giao diện.
2. Thử thủ công ở staging với hai lựa chọn đối ngược, sau đó kiểm nháp, sửa riêng lời thoại, khôi phục và xuất PDF. Kiểm dịch vụ chậm, provider không có cấu hình và tải lại bản chọn khi AI tắt. Theo dõi số lượt sai tiếng, lỗi góp ý, không rõ trạng thái và truy xuất nhầm nguồn theo cấu hình.
3. Nếu trượt G2, giữ giao diện đã qua G1 hoạt động, dừng mở rộng phần AI chưa đạt. Hoàn nguyên bộ prompt và xử lý tương thích cùng nhau. Giữ khả năng đọc, sửa tay và tải lại. Không xóa dữ liệu, không ghi đè lịch sử hay tự cho chạy tiếp yêu cầu dở. Xác nhận lại bằng fixture trước và sau nâng cấp.

## 6. Bản chốt để đo G2

[Kết quả và quyết định](../../evaluations/writing-language/README.md) · [Thử hai lựa chọn và quay lui](../../setup/bilingual-writing.md)

Mỗi bước từ 28 đến 43 đã qua bốn kiểm tra CI trên SHA trong bảng và được squash vào `dev`. Bước 43 là bản dùng cho cả G2 và lần xác nhận. Xem số bước trong [bảng phạm vi](#2-công-việc-và-phụ-thuộc) và lệnh kiểm trong từng PR.

| Bước | PR | SHA đã kiểm | Dòng | CI | Squash |
| --- | --- | --- | ---: | --- | --- |
| 28 | [#597](https://github.com/thomasMinh1995/firstframe-ai/pull/597) | [0a062ba19](https://github.com/thomasMinh1995/firstframe-ai/pull/597/commits/0a062ba199482bc96effd47631db8108c6e6220b) | 413 | [Đã kiểm và squash](https://github.com/thomasMinh1995/firstframe-ai/pull/597/checks) | [ff7c40a7b](https://github.com/thomasMinh1995/firstframe-ai/commit/ff7c40a7bd6eaa5dd06acb5b00b0803cce0b558d) |
| 29 | [#600](https://github.com/thomasMinh1995/firstframe-ai/pull/600) | [b64cfff8d](https://github.com/thomasMinh1995/firstframe-ai/pull/600/commits/b64cfff8d94ef99029bbe9d3cde1c4e659069bad) | 371 | [Đã kiểm và squash](https://github.com/thomasMinh1995/firstframe-ai/pull/600/checks) | [4db8fedb9](https://github.com/thomasMinh1995/firstframe-ai/commit/4db8fedb998b4f575a1c907292b232287bad2fe4) |
| 30 | [#603](https://github.com/thomasMinh1995/firstframe-ai/pull/603) | [1064c08d8](https://github.com/thomasMinh1995/firstframe-ai/pull/603/commits/1064c08d85a0cd02ff9e32b5d250603482de039a) | 220 | [Đã kiểm và squash](https://github.com/thomasMinh1995/firstframe-ai/pull/603/checks) | [3512920cd](https://github.com/thomasMinh1995/firstframe-ai/commit/3512920cded9a77d1e241ae337cee1cf3521a917) |
| 31 | [#606](https://github.com/thomasMinh1995/firstframe-ai/pull/606) | [d7f63ce67](https://github.com/thomasMinh1995/firstframe-ai/pull/606/commits/d7f63ce676787d3fb6afc0b1c26bc9ce2ef52553) | 316 | [Đã kiểm và squash](https://github.com/thomasMinh1995/firstframe-ai/pull/606/checks) | [2edbce8fd](https://github.com/thomasMinh1995/firstframe-ai/commit/2edbce8fdec9261951a14ad1013e7631af9ab476) |
| 32 | [#608](https://github.com/thomasMinh1995/firstframe-ai/pull/608) | [f2805319f](https://github.com/thomasMinh1995/firstframe-ai/pull/608/commits/f2805319fc9c618c9f29315df922ebca50097d93) | 263 | [Đã kiểm và squash](https://github.com/thomasMinh1995/firstframe-ai/pull/608/checks) | [31cb414b6](https://github.com/thomasMinh1995/firstframe-ai/commit/31cb414b67eb3bb9ddc2fbf7f0aae804e6717770) |
| 33 | [#610](https://github.com/thomasMinh1995/firstframe-ai/pull/610) | [15b7d39dd](https://github.com/thomasMinh1995/firstframe-ai/pull/610/commits/15b7d39ddfc36d89f60c1e1535114c6908dd1ab7) | 332 | [Đã kiểm và squash](https://github.com/thomasMinh1995/firstframe-ai/pull/610/checks) | [2818437b3](https://github.com/thomasMinh1995/firstframe-ai/commit/2818437b388339213ead9498b3d17efbcc58dcc5) |
| 34 | [#611](https://github.com/thomasMinh1995/firstframe-ai/pull/611) | [b5772ec75](https://github.com/thomasMinh1995/firstframe-ai/pull/611/commits/b5772ec75b0207e01da94c19cf2a8255218e1bcc) | 370 | [Đã kiểm và squash](https://github.com/thomasMinh1995/firstframe-ai/pull/611/checks) | [a449ae161](https://github.com/thomasMinh1995/firstframe-ai/commit/a449ae161a91a434ba0e4cfe1387cf66c7b7e7a2) |
| 35 | [#612](https://github.com/thomasMinh1995/firstframe-ai/pull/612) | [36d12fdc0](https://github.com/thomasMinh1995/firstframe-ai/pull/612/commits/36d12fdc0955ddf1cd65f0092122161d10d20809) | 366 | [Đã kiểm và squash](https://github.com/thomasMinh1995/firstframe-ai/pull/612/checks) | [d981e0976](https://github.com/thomasMinh1995/firstframe-ai/commit/d981e09763eeaf5770d48e46753c08b4c4525b24) |
| 36 | [#613](https://github.com/thomasMinh1995/firstframe-ai/pull/613) | [ca1a03405](https://github.com/thomasMinh1995/firstframe-ai/pull/613/commits/ca1a03405dec6d1d320f7c5ed7a94eacf21b7515) | 427 | [Đã kiểm và squash](https://github.com/thomasMinh1995/firstframe-ai/pull/613/checks) | [1240d980d](https://github.com/thomasMinh1995/firstframe-ai/commit/1240d980dcf3d345cfec31f645fbf269e408e63b) |
| 37 | [#616](https://github.com/thomasMinh1995/firstframe-ai/pull/616) | [002cd504b](https://github.com/thomasMinh1995/firstframe-ai/pull/616/commits/002cd504bb54eded63adf95c0a58870bba36e9d3) | 483 | [Đã kiểm và squash](https://github.com/thomasMinh1995/firstframe-ai/pull/616/checks) | [93d7fc705](https://github.com/thomasMinh1995/firstframe-ai/commit/93d7fc7059d2e75e5cdda21bf6051f580c29a57c) |
| 38 | [#619](https://github.com/thomasMinh1995/firstframe-ai/pull/619) | [9fc295c3a](https://github.com/thomasMinh1995/firstframe-ai/pull/619/commits/9fc295c3a4863ff565e3c43a71c4ba188ed09379) | 447 | [Đã kiểm và squash](https://github.com/thomasMinh1995/firstframe-ai/pull/619/checks) | [8d06dde4b](https://github.com/thomasMinh1995/firstframe-ai/commit/8d06dde4b964aa60995901109a7490c4d3997494) |
| 39 | [#620](https://github.com/thomasMinh1995/firstframe-ai/pull/620) | [11fa810bc](https://github.com/thomasMinh1995/firstframe-ai/pull/620/commits/11fa810bc25fb9e80abce3c1da912f1d049e56ef) | 463 | [Đã kiểm và squash](https://github.com/thomasMinh1995/firstframe-ai/pull/620/checks) | [890399524](https://github.com/thomasMinh1995/firstframe-ai/commit/890399524e02d1b7bbc2dcebce2ec735a1f0fa4e) |
| 40 | [#621](https://github.com/thomasMinh1995/firstframe-ai/pull/621) | [894c29ba4](https://github.com/thomasMinh1995/firstframe-ai/pull/621/commits/894c29ba44b093ec8164900fe64b93a6db97ab82) | 417 | [Đã kiểm và squash](https://github.com/thomasMinh1995/firstframe-ai/pull/621/checks) | [48c5380bb](https://github.com/thomasMinh1995/firstframe-ai/commit/48c5380bbb40f0cc4cef4dda2eb0180192f3bcc4) |
| 41 | [#622](https://github.com/thomasMinh1995/firstframe-ai/pull/622) | [76ca34772](https://github.com/thomasMinh1995/firstframe-ai/pull/622/commits/76ca34772427742c680d58ac78c725d5a35c3256) | 350 | [Đã kiểm và squash](https://github.com/thomasMinh1995/firstframe-ai/pull/622/checks) | [75a5519d5](https://github.com/thomasMinh1995/firstframe-ai/commit/75a5519d50ec6b7bbe239fc5fdbc99f4dfe8f86e) |
| 42 | [#623](https://github.com/thomasMinh1995/firstframe-ai/pull/623) | [59a955ba5](https://github.com/thomasMinh1995/firstframe-ai/pull/623/commits/59a955ba5a7bc44ff1d619d6f10f8ad36cd06937) | 480 | [Đã kiểm và squash](https://github.com/thomasMinh1995/firstframe-ai/pull/623/checks) | [3b735f3bd](https://github.com/thomasMinh1995/firstframe-ai/commit/3b735f3bd60b88383852b4e68a3c11b20171b357) |
| 43 | [#624](https://github.com/thomasMinh1995/firstframe-ai/pull/624) | [5c7ac1e49](https://github.com/thomasMinh1995/firstframe-ai/pull/624/commits/5c7ac1e4941ea374152b91340d07a18694ee1271) | 428 | [Đã kiểm và squash](https://github.com/thomasMinh1995/firstframe-ai/pull/624/checks) | [6a77b5635](https://github.com/thomasMinh1995/firstframe-ai/commit/6a77b563534bb902b154e16c8b14068448f7cb06) |

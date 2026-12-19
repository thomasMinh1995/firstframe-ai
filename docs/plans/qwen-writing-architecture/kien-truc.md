# Kiến trúc đề xuất cho luồng sáng tác Firstframe

[Kế hoạch và thứ tự PR](plan.md) · [Đo G2](danh-gia-g2.md) · [Kiến trúc hiện tại](../../architecture.md) · [Hợp đồng trả lời](../../structured-output-contracts.md)

## 1. Thay đổi ở đâu

Giữ FastAPI, lớp điều phối, `StructuredProvider`, kho dự án và thao tác duyệt hiện có. Bổ sung các hàm thuần trong `backend/app/application` và bộ chuyển đổi ở biên giao tiếp với model. Không thêm dịch vụ suy luận, cơ sở dữ liệu, hàng đợi hoặc bước dịch. Các tên mới dưới đây là đề xuất. Cùng một quy tắc phải dùng được từ thao tác thủ công và từ [tạo nháp](../../../backend/app/application/draft_workflow.py).

| Nơi quyết định | Dữ liệu cần đọc | Kết quả và nơi phải kiểm lại |
|---|---|---|
| Xác định đích | `response_language` đã lưu, ý tưởng đúng phiên bản và loại thao tác | Đích `vi` hoặc `en` đã chốt. Nếu tự nhận diện chưa chắc, yêu cầu chọn tay trước khi gửi |
| Lấy ý tác giả | `AuthorContext`, nguồn dàn cảnh và kịch bản đã chốt, trường do tác giả nhập hoặc xác nhận, lệnh hiện tại trong đúng phạm vi | Danh sách yêu cầu có dẫn chứng. Dựng lại từ bản nguồn cho mỗi bước |
| Chuẩn bị yêu cầu | Đích, nguồn gốc, yêu cầu liên quan, thẻ và cảnh đích, ngữ cảnh liền kề cần thiết | Một `StructuredRequest` gắn phiên bản. Kiểm kích thước trước khi gửi |
| Đọc kết quả | Đầu ra thô, schema, khóa nguồn và phiên bản | Kiểm cấu trúc, tiếng, hành động, trích dẫn và phạm vi trên bản thô và phần lắp ghép |
| Lưu và chuyển bước | Khung hợp lệ, thông tin gốc, kết quả rà soát riêng biệt | Kiểm lại trước khi cấp làm nguồn, khi nhận nháp, khi áp dụng và khi tiếp tục sau gián đoạn |
| Hiển thị | Mã hữu hạn, bước, phạm vi và trạng thái xác nhận lưu | Dùng tiếng giao diện hiện tại. Giữ bản đang viết, hành động tiếp theo và nguồn được phép xem |

**Ví dụ theo đề vé tàu.** Mẹ đặt vé, con gái cất vào túi, hai người dừng ở cửa và con chưa quyết định. Hệ thống giữ bốn điều cùng vị trí trong ý tưởng. Nếu Phần giữa viết con lên tàu, phần Kết thúc ghi “vẫn phân vân” cũng không hóa giải mâu thuẫn. Phải dừng trước khi dùng khung đó để dàn cảnh. Nếu đoạn cuối chỉ miêu tả bàn tay mà chưa thể suy quyết định, ghi chưa rõ. Người viết có thể sửa và lưu một kết khác trong bản họ làm chủ.

## 2. Phân tách nguồn và ổn định phiên bản

- Dùng [`TextProvenance.is_author_choice`](../../../backend/app/api/schemas/provenance.py) và [đường ghi phía server](../../../backend/app/application/provenance.py). Chỉ nguồn do tác giả nhập hoặc xác nhận rõ mới tạo luật cứng. Việc nhận bản nháp AI không tự xác nhận mọi dữ kiện do AI thêm. Câu hỏi bỏ trống, ví dụ minh họa, gợi ý, tóm tắt AI và `legacy_unknown` không tạo nghĩa vụ mới.
- Tái dùng `author_texts`, `scene_requirements` và các điểm cắt của [outline_cuts.py](../../../backend/app/application/outline_cuts.py). Mỗi yêu cầu dự kiến gồm `source_ref`, phiên bản hoặc băm nguồn, khoảng ký tự gốc nửa mở, phạm vi phim/cảnh/khối, loại, người làm, người nhận, vật, số lần, thứ tự, cực tính, trạng thái cuối, nguyên văn và mức chắc chắn khi có căn cứ. Giữ riêng “cấm”, “chưa xảy ra”, “chưa quyết định” và “bắt buộc”. Không bắt model chép dãy ID hay đoán vị trí ký tự.
- Chỉ chuẩn hóa NFC và cách viết để **so khớp**, giữ ánh xạ về chuỗi gốc. Cùng câu lặp hai nơi cần vị trí riêng. Không suy người nói từ đại từ mơ hồ, ghép hai tên hoặc tự dịch từ đa nghĩa thành sự thật. Nếu nhiều mệnh đề tác giả xung đột thật, hiện đúng phạm vi cần xem lại. Không chọn ngầm một bản, không dùng gợi ý AI để ghi đè lựa chọn.
- Truyền phần liên quan của danh sách trên kèm nguyên văn hoặc tham chiếu đến đoạn nguyên văn đã có. Không nhân đôi toàn bộ ý tưởng trong prompt. Ngữ cảnh gần ưu tiên cảnh đích, mốc trước/sau, điều cấm, lời khóa và lệnh sửa. Khi quá dài, bỏ phần phụ theo [kiểm giới hạn](../../../backend/app/application/screenplay_context.py), đo lại cả schema, dừng trước gửi nếu vẫn quá. Không cắt âm thầm nguồn bắt buộc. Giữ ước tính byte tách khỏi số token thật.
- Tái tạo theo `revision`, nguồn đã chụp của bản đang viết và đích riêng của lệnh. Không đọc nhầm bản ý tưởng mới nhất khi đang viết tiếp từ bản cũ. Từ chối khi sai phiên bản, yêu cầu cũ hoặc nguồn đã đổi giữa xem trước và nhận. Giữ tính lặp an toàn của `request_id`, không tự phát lại lần gửi chưa rõ. Không lưu thêm bản sao dữ kiện nhạy cảm hoặc yêu cầu nâng cấp dữ liệu cũ.

## 3. Kiểm soát từng hành động

| Trường hợp | Chặn khi đã có đủ căn cứ | Ca phải giữ hợp lệ hoặc chuyển người đọc |
|---|---|---|
| Im lặng | Lời thoại trong cảnh có lệnh cấm rõ, kể cả sau dấu phẩy ở hai ngôn ngữ | “Không bắt buộc có lời thoại”, giả định, câu hỏi, nội dung trích, cảnh khác |
| Nguyên văn | Mất chữ, dấu câu, nhân đôi, nhầm người nói, biến lời nói thành hành động ở nơi bắt buộc có thoại | Câu xen tiếng nguyên vẹn, tên riêng, tiêu đề được trích, lời cùng chữ nhưng thuộc phạm vi khác |
| Vật và người | Đổi vai đã rõ, chuyển vật hai lần, hành động bị đảo thứ tự, đổi vật có căn cứ chắc | Đổi cách diễn đạt tương đương, trùng tên chưa phân vai, cùng loại vật nhưng nhiều vật khác nhau |
| Phủ định và điểm cắt | Thực hiện điều bị cấm, hành động “chưa” đã xảy ra, khẳng định đi hoặc ở khi quyết định còn mở | Nhắc lại điều cấm bằng lời, lựa chọn giả định, thiếu thông tin, quyết định đã được tác giả chốt |
| Ngôn ngữ | Phần mới có bằng chứng rõ sai đích ở bất kỳ bước nào, kể cả sau ghép | Tên, thuật ngữ, trích đúng nguyên văn, câu quá ngắn hoặc chưa đủ tín hiệu |

Kiểm các phần theo chức năng. Không áp số đếm xuyên qua bản tóm tắt và bản diễn lại hành động đó. Đếm trên một chuỗi sự kiện trong cùng phiên bản, cả khi qua ranh giới cảnh. Kiểm lời thoại nguyên khối ở kịch bản, chấp nhận khung kể lại đúng hành vi nói khi phiếu cho phép. Khi chỉ sửa một khối, kiểm hậu quả trên ngữ cảnh cần thiết nhưng không gắn lỗi cũ của khối khác cho sửa mới.

**Ba mức kết luận.** Phù hợp với các kiểm tra đã thực hiện, mâu thuẫn có dẫn chứng, hoặc chưa đủ căn cứ. Vắng luật khớp không chứng minh giữ nghĩa. Chặn mâu thuẫn rõ trên nội dung AI trước khi công bố. Khi thiếu căn cứ, giữ cảnh báo để rà và không tính là xác minh. Dữ kiện mơ hồ không biến thành lệnh cấm. Bản người viết tự nhập luôn có đường lưu, đọc và xuất như hiện tại.

## 4. Thay các hợp đồng khó bằng việc hẹp hơn

### Làm rõ, khung và dàn cảnh

- [workflow.py](../../../backend/app/application/workflow.py) đang phân biệt prompt 3B và ngữ cảnh mặc định. Với yêu cầu chéo tiếng, đặt đích ở phần điều khiển, phân biệt văn bản nguồn, tên và trích dẫn cần giữ với phần cần viết mới. Ưu tiên người thực hiện, hành động, người nhận và vật. Không ép dịch lời khóa, tự điền câu trả lời, lấy gợi ý làm nguồn hoặc đưa từ điển đáp án của bài kiểm vào sản phẩm.
- Thử một lần lập khung loại ngắn khi có một tình huống ngắn, không có yêu cầu nhiều cảnh, thời lượng, điểm cắt chia cảnh hoặc trường bổ sung bắt buộc. Điều kiện định tuyến đề xuất là ý tưởng tối đa 600 ký tự NFC, không có phân cảnh, chỉ dẫn dài hoặc nhiều địa điểm đã xác định. Ghi lý do chọn, kiểm biên 599/600/601, không dùng ID đề. Trường hợp phân loại mơ hồ dùng đường đầy đủ đã kiểm. Chọn **trước** khi gửi, tuyệt đối không gọi đường đầy đủ lần hai khi bản ngắn sai.
- Hợp đồng ngắn đề xuất gồm `title`, `logline`, `beginning`, `middle`, `last_visible_beat`. Tách trường cuối khỏi yêu cầu giải quyết xung đột. Bộ chuyển đổi tạo `_LLMPlanningArtifact` với ba `PlanSection` ổn định mang tên `Beginning`, `Middle`, `Ending`. Không dựng tám nhóm nội dung giả. Giữ kiểm tựa khóa, câu hỏi mở, tiếng, nguồn, quyết định và đầu ra `StoryDraft`. Không đưa qua `checked_title` với model sai kiểu. Tách hàm chung kiểm các phần thực sự giữ lại.
- Bắt buộc chứng minh tính tương thích từ [schema dự án](../../../backend/app/api/schemas/projects.py) qua [StoryPlanEditor](../../../frontend/app/StoryPlanEditor.tsx), chỉ mục thẻ, góp ý, dàn cảnh, ghi lịch sử, khôi phục và PDF. Không chuyển đổi ngầm bản cũ giữa 10 và 3 mục. Khi trường mở rộng là bắt buộc, dùng đường đầy đủ. Phát triển chủ đề, phong cách hay xung đột sau khi giữ được mạch sự kiện là bước riêng theo nhu cầu, chưa thêm lần gọi ở đợt này.
- Khung AI mâu thuẫn có dẫn chứng dừng **trước** `on_planned` và lưu làm nguồn. Giữ danh tính thao tác và lý do thất bại, không tạo bản có thể nhận. Góp ý lỗi trên khung hợp lệ vẫn giữ checkpoint khung. Kiểm lại khung cũ khi dùng làm nguồn cho AI. Ở dàn cảnh, kiểm cả cảnh sửa, chuyển tiếp và bản nhận qua [scene_suggestions.py](../../../backend/app/application/scene_suggestions.py) cùng [adoption_language.py](../../../backend/app/application/adoption_language.py).

### Góp ý có dẫn chứng

- Giữ một nhận xét chính như [hợp đồng hiện tại](../../../backend/app/application/revision_review.py). Trước khi gửi, chọn các đoạn có liên quan đến hành động, người nói, câu trích, quyết định và trạng thái cuối. Với bản đầu, bao quát ba mốc. Khi góp ý phần vừa sửa, giữ phạm vi thẻ thay đổi và thẻ lân cận được phép. Nếu đoạn kết ngoài phạm vi thì không tự mở rộng dẫn chứng. Không mặc định chọn thẻ đầu hoặc luôn ép thẻ cuối.
- Dùng ID quyết định cha có thật và chỉ dẫn chứng cứ con theo điều cần kiểm, chẳng hạn một hành động và một điểm dừng cùng thuộc `idea`. Kiểm đủ, duy nhất, trích liên tục đúng thẻ và đúng người. Đối chiếu mâu thuẫn bằng mã trước. Chỉ suy kết luận có căn cứ, giữ `uncertain` khi còn mơ hồ. Chọn lỗi ưu tiên, không bỏ qua mâu thuẫn còn lại. Chuyển về một kiểm tra cho mỗi quyết định cha theo hợp đồng hiện tại. Nếu không biểu diễn trung thực, không công bố gợi ý đó.
- Nếu `suggestion.strip()` thật sự rỗng, ứng dụng suy `suggestion_comparison=not_applicable` và lý do kỹ thuật trên bản dùng để kiểm. Không sửa đầu ra thô. Có đề xuất thì kiểm kết quả sau sửa theo mọi lựa chọn, kể cả quyết định ngoài thẻ đích. Không xóa đề xuất vi phạm để biến lỗi thành thành công. Luôn qua `validate_decision_checks`, kiểm trích, `validate_feedback_for_publication` và kiểm tiếng theo đường áp dụng. Không đổi hành vi Gemini, nhánh có thứ tự riêng hay quy tắc cảnh hiện có.
- Giữ riêng kết quả góp ý khung và rà từng cảnh. Tái dùng mã từ [#633](https://github.com/thomasMinh1995/firstframe-ai/pull/633) và điểm gọi `card_review_guidance` đã tách trong [#634](https://github.com/thomasMinh1995/firstframe-ai/pull/634). Kiểm băm chỉ dẫn Qwen thử riêng, không ghi vào khóa `gemini_plan_review`. Không dùng tỷ lệ phản hồi đúng schema làm đại diện cho tỷ lệ phát hiện. Không đưa nguyên văn đề xuất bị chặn vào UI.

### Viết và sửa thoại

- Sau khi ghép ở [screenplay_writing.py](../../../backend/app/application/screenplay_writing.py), kiểm cảnh thực nhận ở cả đường thường, đường có thời lượng và đường `can_compose` của 7B. Dữ liệu AI chưa được xác nhận không được trở thành quy tắc cao hơn ý tưởng ban đầu. Chỉ chấm tiếng của phần mới, kiểm mâu thuẫn trên cảnh sau lắp ghép. Khi đưa dữ kiện vào bước rà, chỉ gửi sự kiện liên quan đến cảnh, khối và lời trích đang xét. Đường đánh giá cách diễn đạt từng khối vẫn nhận ngữ cảnh hẹp, tránh lặp lại toàn bộ ý tưởng cho mọi khối.
- Khi `scope=blocks`, `dialogue_only=true` và chọn một thoại tự do, đầu ra duy nhất là `{"text":"…"}` theo schema nghiêm ngặt. Lấy ID, `expected`, loại khối và người nói từ bản nguồn bất biến đã kiểm ở server. Không nhận ID, tên, chỉ thị hoặc khối phụ từ model. Dựng lại `BlockRevisionResult` rồi chạy toàn bộ kiểm cũ. Lệnh rút ngắn rõ ràng cần câu ngắn hơn và không rỗng. Lệnh khác không bị ép rút ngắn. Ca nhiều khối vẫn theo đường cũ. Câu đã khóa không gửi sửa tự động.
- Giữ `review_id`, `note_id`, đối chiếu nguyên văn, nguồn cảnh, quyền nhận bản, bản xem trước, thao tác quay lại và hoàn tác theo đường sẵn có. Kiểm lại khi áp dụng qua cả endpoint riêng và cập nhật dự án. Đổi cảnh trong lúc chờ không đổi đích kết quả. Người viết tự chỉnh không bị ghi nhận là văn bản AI vừa tạo.

## 5. Tín hiệu và cách tác giả phục hồi

PR 9 thống nhất mã lỗi trước khi kết nối UI ở PR 17. Đề xuất `author_intent_conflict` cho mâu thuẫn được chứng minh và `writing_evidence_uncertain` cho cảnh báo cần đọc. Chỉ dùng tín hiệu hữu hạn, bước, tên trường hợp lệ và số cảnh khi xác định được. Dùng lại `generated_language_mismatch`, `unsafe_suggestion` và lỗi phiên bản hiện có. Phân biệt lỗi chặn và cảnh báo trong HTTP, sự kiện cuối của luồng và mục nháp. Giữ kiểu cũ cho dữ liệu cũ. Không dùng `WorkflowItem.error_code` để báo thành công chưa chắc chắn. Với gợi ý cần đọc lại, dùng siêu dữ liệu tùy chọn, mặc định vắng mặt và tách khỏi trạng thái đã lưu. Kiểm client cũ trước khi bật. Xác thực danh sách mã ở [schema nháp](../../../backend/app/api/schemas/draft_runs.py), giữ lỗi đoạn con và kiểm GET sau mở lại.

[Tài liệu thiết kế](../../../DESIGN.md), [Vải đầu mùa](../../../README.md), [fixture Workspace](../../../backend/tests/ui_workspace_fixture.py), [globals.css](../../../frontend/app/globals.css) và [storyWorkspace.css](../../../frontend/app/storyWorkspace.css) là nguồn thao tác và nội dung thật. Giữ phản hồi cạnh phần liên quan để tác giả đối chiếu ngay khi viết. Dùng vùng trạng thái, `form-message`, màu lỗi và `--focus` đang có. Không thêm màu, thư viện hay hiệu ứng. Dùng danh mục VI/EN, không đưa trích dẫn tác giả qua hàm dịch.

| Trạng thái | Phản hồi và thao tác |
|---|---|
| Chưa có nguồn hoặc chưa rõ tiếng đích | Giữ nội dung. Nếu cần chọn tay đưa tiêu điểm đúng bộ chọn và chờ lưu trước khi gửi |
| Đang xử lý | Hiển thị đúng bước, chặn gửi trùng, giữ bản cũ đọc được. Đổi giao diện không làm đổi lệnh |
| Đã có cảnh hoặc phương án | Cho xem trước trong đúng cảnh và bản. Chỉ nhận khi tác giả chọn **Dùng phương án và lưu**. **Quay lại** giữ nguyên bản |
| Chưa chắc về tiếng hoặc nghĩa | Ghi rõ phần cần đọc đối chiếu. Không coi là xác minh thành công. Không chặn hàng loạt câu ngắn hoặc tên riêng |
| AI trái yêu cầu có chứng cứ | Nêu bước và cảnh nếu có, cho xem nguồn được phép, sửa tay hoặc chủ động tạo yêu cầu mới. Không hiện văn bản bị từ chối như bản đã lưu |
| Khung có sẵn, góp ý bị chặn | Giữ khung và trạng thái góp ý riêng. Lý do của khung không thay thế lỗi rà từng cảnh |
| Nguồn đổi, đến muộn, lỗi mạng hay kết quả chưa rõ | Giữ nội dung chưa lưu, tải lại trạng thái đúng ID, yêu cầu xem lại khi nguồn đổi. Không tự chạy lại, không tự chuyển cảnh hay ghi đè |

## 6. Cấu hình thử, giám sát và quay lui

- Đề xuất một biến backend `FIRSTFRAME_QWEN_WRITING_V2` mặc định tắt, chỉ hiệu lực khi `FIRSTFRAME_BILINGUAL_AI=true`, môi trường cục bộ, nhà cung cấp Ollama và đúng họ model được khóa. Tách cờ UI. Dùng một bản cấu hình bất biến cho toàn lệnh, gồm phiên bản quy tắc, hợp đồng từng bước, khóa model và danh sách lựa chọn theo model từ PR 19. Không thêm cờ theo từng lỗi hoặc ngoại lệ theo đề.
- Ghi phiên bản có hiệu lực vào cấu hình khi bật, khóa lại phạm vi nguồn và đích. [`configuration`](../../../backend/app/application/draft_workflow.py) đang băm mọi `*.md` trong thư mục prompt. Đặt chỉ dẫn V2 ở vùng riêng được băm khi bật hoặc tách danh sách tệp có kiểm tương thích, tránh vô tình đổi băm V1. Không sửa băm lịch sử. So cả schema, phiên bản hợp đồng và digest tại lần tiếp tục. Cấu hình khác thì dùng `configuration_changed`, không phát lại kết quả khác nguồn.
- Cả hai cờ backend tắt hoặc chỉ cờ V2 bật phải giữ luồng mặc định. Chỉ bật cờ song ngữ phải tái hiện V1. Bật cả hai trên hồ sơ hợp lệ mới dùng V2. Thiếu cấu hình V2 trong thử nghiệm phải báo lỗi đo thay vì âm thầm tính điểm V1. Ghi số lần dùng từng đường, lý do bỏ qua, vi phạm theo bước, chặn nhầm, thời gian và số lần gửi. Không đưa bản thảo hoặc mã tài khoản vào log.
- Nếu có sai nguồn, tự áp dụng, lỗi mất dữ liệu hoặc vượt ngân sách, dừng chiến dịch và giữ bằng chứng. Khi quay lui, tắt cờ V2 trên backend tương thích, tắt thêm thử nghiệm song ngữ nếu cần, khởi động lại tiến trình thử. Kiểm đọc lịch sử, sửa tay, khôi phục và tải lại cùng ID PDF. Không hạ phiên bản ghi dữ liệu, không xóa bản thử, không tự tiếp tục yêu cầu dở. Không thay đổi triển khai production.

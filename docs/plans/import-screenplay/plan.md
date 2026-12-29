# Nhập kịch bản có sẵn vào FirstFrame

**Trạng thái** · Đã kiểm tra kỹ thuật A1–A9 cho #874 trên fixture cách ly. Xem [bằng chứng và cách thử](acceptance.md). Cờ mặc định tắt. Chưa thử với tác giả hoặc phát hành. Mốc khảo sát là `dev` tại `ffd03d1e5514d4548fae4e7d6b9401e778a4fb82`. Đối chiếu lại khi bắt đầu vì Workspace và tour đang có thay đổi riêng. Các giới hạn mới, ngưỡng và ước lượng dưới đây là đề xuất.

## 1. Tác giả cần làm được gì?

Tôi đã có kịch bản trong Claude, Codex hoặc trình soạn thảo. Tôi muốn đưa bản đó vào FirstFrame, kiểm tra xem ứng dụng tách cảnh và gán lời cho ai, sửa nhầm lẫn rồi tiếp tục viết. Khi cần, tôi có thể đối chiếu với nguyên văn và lấy lại bản đầu tiên đã duyệt.

**Đích của lần nhập đầu** là mở đúng cảnh đầu của một dự án mới trong **Viết & sửa**. Người viết sửa một câu, tải lại, đọc đúng bản đã lưu và xuất PDF. Dự án đang mở trước đó vẫn nguyên vẹn. Không bắt buộc đi lại từ Chất liệu, tạo Story Plan bằng AI hay có khóa API.

| Phạm vi | Quyết định đề xuất |
|---|---|
| Bản đầu | Dán văn bản, chọn một tệp UTF-8 `.txt` hoặc `.fountain`, tiếng Việt và Anh. Nhận diện tiêu đề cảnh, hành động, người nói, thoại nhiều dòng. Chọn lại ngôn ngữ và tên phim. |
| Phân tích | Bộ quy tắc chạy trong trình duyệt, kết quả lặp lại được. Không gửi bản thảo để phân tích. Chỉ gửi sang backend FirstFrame khi bấm xác nhận. Không gọi provider, không tính lượt AI. |
| Lưu | Mỗi lần xác nhận hợp lệ tạo một dự án mới. Giữ riêng nguyên văn đã nhận cùng bản v1 đã duyệt. Không ghi vào dự án cũ, không tự chọn bản xuất PDF. |
| Sau bản đầu | DOCX, PDF/OCR, FDX, định dạng Fountain nâng cao, nhập thành phiên bản của dự án cũ, phân tích tâm lý hoặc cốt truyện bằng AI, kết nối trực tiếp MCP. Đánh giá từng mục bằng nhu cầu thực tế. |

## 2. Hành trình và tiêu chí giao diện

| Bước | Tác giả thấy và làm | Điều kiện chuyển tiếp |
|---|---|---|
| 1. Mở | **Nhập kịch bản** cạnh **Dự án mới** trong bộ chọn dự án, cả khi thư viện trống. Giải thích sẽ tạo dự án riêng. | Tạm dừng tour. Giữ dự án, cảnh, vùng cuộn, con trỏ, sửa dở. Chưa gọi tạo dự án. |
| 2. Đưa bản vào | Chọn **Dán văn bản** hoặc **Chọn tệp**. Hiển thị giới hạn, loại tệp, tùy chọn Văn bản / Fountain và thông báo về nơi xử lý. | **Phân tích cấu trúc** chỉ hoạt động khi có nội dung hợp lệ. Đổi nguồn sau khi sửa phải hỏi trước. |
| 3. Kiểm tra | Trái là nguyên văn đánh số dòng, phải là cách FirstFrame hiểu từng cảnh. Chọn khối để thấy dòng nguồn và ngược lại. Phía trên hiện số cảnh, lượt thoại và mục cần xem. | **Xem chỗ cần xác nhận** đưa tới lỗi đầu tiên. Cho duyệt theo thứ tự hoặc theo cảnh. Mỗi cảnh hiện người nói và số đoạn. |
| 4. Sửa cấu trúc | Đổi loại, tách/gộp các dòng liền nhau, đổi ranh giới cảnh, gán người nói, đặt tên cảnh thiếu, hoàn tác. Phần chỉ giữ trong nguồn phải được đánh dấu rõ. | Không sửa nguyên văn. Cho xem trước mọi chuyển đổi. Cảnh không có thoại hợp lệ. Đổi ranh giới phải tính lại lỗi và bỏ xác nhận liên quan. |
| 5. Chốt | Xem **Bản sẽ nhập** ở chế độ đọc như kịch bản, tên phim, ngôn ngữ, dàn cảnh dẫn xuất và các dòng chỉ lưu ở nguồn. Có **Quay lại sửa**. | Chỉ mở **Xác nhận & tạo dự án** khi hết lỗi và mọi lựa chọn mơ hồ đã chốt. Cho biết bản gốc sẽ lưu riêng. Mọi thay đổi sau đó vô hiệu lần xem trước. |
| 6. Tiếp tục | Hiển thị **Đang tạo dự án…** rồi mở **Viết & sửa**, focus tiêu đề cảnh đầu. Có **Xem bản gốc** và **Bản đã nhập** trong lịch sử. | Chỉ báo thành công sau khi nhận dự án hợp lệ từ server. Nếu chưa rõ trạng thái ghi, dùng **Kiểm tra kết quả nhập** trước khi thử lại. |

Trên 320 và 390 px, chuyển giữa **Bản gốc** và **Bản sẽ nhập** tại cùng dòng, giữ vị trí khi quay lại. Chỉ dùng chữ và biểu tượng có nhãn cho trạng thái. Kiểm bàn phím, IME tiếng Việt, trình đọc màn hình, focus sau lỗi, Escape và cảnh báo mất sửa. Không dùng màu làm tín hiệu duy nhất. Mọi chuỗi có bản VI/EN theo ngôn ngữ UI độc lập với ngôn ngữ phim.

Trước khi gửi, **Hủy** đóng và trở về đúng chỗ cũ. Nếu đã sửa, hỏi trước khi bỏ. Báo bản xem trước chỉ tồn tại trong thẻ này, cảnh báo khi đóng/tải lại lúc có sửa. Xóa bộ nhớ phiên nhập khi đăng xuất hoặc đổi tài khoản. Khi yêu cầu ghi đã rời máy, đóng giao diện không đồng nghĩa hủy giao dịch.

### Ca mẫu xuyên suốt · Vải đầu mùa

```text
NGOẠI. NGÕ – CHIỀU
Hai túi vải kéo lệch ghi đông. Huy xuống dắt xe.

NỘI. BẾP – CHIỀU
Huy đặt túi lên bàn.

MẸ
Ngồi xuống ăn với mẹ đi.

Mẹ kéo ghế cạnh mình.
```

Kỳ vọng hai cảnh, ba khối hành động, một khối thoại của MẸ. Đúng thứ tự và dấu câu. Đổi riêng dòng MẸ thành một dòng mơ hồ, yêu cầu tác giả gán lại người nói, quay lại kiểm và xác nhận. Sửa một câu ở cảnh 2 trong editor. Cảnh 1, nguyên văn và bản nhập v1 giữ nguyên. Chọn v1 để tải PDF sau khi có v2 và kiểm lại câu thoại thuộc v1.

## 3. Quy tắc nhận diện và bảo toàn văn bản

Dựa trên [cú pháp Fountain](https://fountain.io/syntax/), công bố rõ tập con hỗ trợ. Có bộ ca riêng cho văn bản tiếng Việt thường gặp khi sao chép từ trình chat. Không mô tả bản đầu là tương thích đầy đủ Fountain.

1. **Đọc nguồn.** Kiểm kích thước trước khi đọc. Giải mã UTF-8 nghiêm ngặt, nhận BOM, giữ nguyên chuỗi gốc, phân biệt CR, LF và CRLF. Với clipboard, mốc gốc là văn bản trình duyệt nhận được. Duy trì danh sách dòng và dấu xuống dòng. Chỉ chuẩn hóa Unicode, khoảng trắng và chữ hoa trên bản dùng để nhận diện. Từ chối tệp nhị phân, NUL, Unicode lỗi và nội dung rỗng với hướng dẫn cụ thể.
2. **Tách cảnh.** Nhận `INT.`, `EXT.`, `INT./EXT.`, `I/E.`, `NỘI.`, `NGOẠI.`, `NỘI/NGOẠI.` ở đầu dòng và tiêu đề ép bằng một dấu chấm hợp lệ trong Fountain. Phân biệt dấu ba chấm. Đánh dấu các mẫu `CẢNH 2`, heading Markdown, dòng viết hoa mơ hồ. Không suy diễn cảnh chỉ vì có chữ hoa.
3. **Phân khối.** Dòng tên viết hoa đứng riêng kèm câu tiếp theo là ứng viên người nói. Kiểm ranh giới, dòng trống, từ khóa chuyển cảnh và vị trí. Hỗ trợ `@Tên`, `!hành động` trong Fountain. Với `MẸ: ...` cho xem đề xuất tách riêng, tránh hiểu giờ giấc hay chú thích là thoại. Giữ xuống dòng trong cùng lượt thoại. Tên có dấu, nhiều từ, O.S. và V.O. giữ nguyên. Không tự đồng nhất biệt danh.
4. **Xử lý ngoại lệ.** Tên thiếu thoại, chỉ dẫn trong ngoặc, song thoại, chú thích, tiêu đề trang, số cảnh, chuyển cảnh, khối Markdown, ghi chú của AI và văn bản trước cảnh đầu cần cách xử lý hiển thị được. Chọn giữ nguyên trong khối phù hợp, tách thành hành động hoặc chỉ giữ trong nguồn. Phần chỉ giữ trong nguồn cần tác giả chọn rõ, không xuất ra PDF. Không thực thi HTML, đường dẫn hoặc chỉ dẫn trong kịch bản.
5. **Thiếu tiêu đề.** Cho tạo một cảnh từ đoạn văn, nhập tên tay hoặc tách nhiều cảnh theo dòng. Không tự bịa nội ngoại, thời điểm, chủ đích hoặc người nói. Cảnh trống cần gộp hoặc xử lý lại trước khi chốt.
6. **Bảo toàn.** Dùng khoảng dòng đánh số từ 1, gồm cả hai đầu. Mỗi dòng có đúng một vai trò trong bản đồ nguồn, kể cả dòng trắng, tên nhân vật, ký hiệu và dòng chỉ lưu nguồn. Không trùng, mất hoặc đảo dòng. Cho phép nhiều khối dùng cùng tên qua liên kết, không nhân đôi dòng gốc. Tách trong một dòng chỉ qua phép chuyển có tên như `inline_dialogue`. Mọi biến đổi lúc nhập hiển thị được và có thể đảo. Viết lại văn phong để sau khi vào editor.

**Hai mức kiểm tra.** Lỗi cấu trúc, vượt giới hạn, mất dòng, thiếu người nói hoặc khối rỗng chặn xác nhận. Trường hợp có nhiều cách hiểu yêu cầu quyết định tại đúng dòng. Cho phép chọn giữ nguyên khi hợp lệ. Không hiển thị phần trăm tin cậy chưa hiệu chuẩn.

## 4. Hợp đồng kỹ thuật

### 4.1. Kiến trúc và trách nhiệm

```text
Dán / tệp UTF-8 → nhận diện theo dòng trên máy → tác giả hiệu chỉnh
→ bản duyệt bất biến → POST xác nhận → kiểm tra lại nguồn và cấu trúc
→ giao dịch SQLite → ProjectResponse → Viết & sửa → lịch sử / PDF
```

- Frontend đề xuất `frontend/app/screenplayImport/` với bộ đọc, bộ nhận diện, trạng thái duyệt, kiểm giới hạn và màn hình riêng. Tách khỏi [Workspace](../../../frontend/app/Workspace.tsx). Dùng [authenticatedFetch](../../../frontend/app/authRequest.ts) và [isProject](../../../frontend/app/projectsApi.ts). Bỏ kết quả đọc tệp đến muộn nếu nguồn, tài khoản hoặc phiên nhập đã đổi.
- Backend đề xuất `api/schemas/screenplay_import.py`, `application/screenplay_import.py`, `api/routes/screenplay_imports.py` và phương thức ghi riêng ở [ProjectStore](../../../backend/app/application/project_store.py). Dùng lại schema và kiểm tra nghiệp vụ hiện có. Server xác minh phép ánh xạ đã duyệt, không chạy lại thuật toán phỏng đoán tên nhân vật.
- Đặt route tạo mới ngoài `/api/projects/{id}`. [AuthenticationMiddleware](../../../backend/app/api/auth.py) tra quyền dự án theo đoạn ngay sau `projects`. Mọi route dưới `/api/` tiếp tục yêu cầu xác thực theo chế độ đang dùng. Tuyệt đối không nhận chủ sở hữu từ client.

### 4.2. API đề xuất

| Yêu cầu | Hành vi |
|---|---|
| `POST /api/screenplay-imports` | Chỉ gửi sau khi duyệt. Tạo mới trả 201 và `ProjectResponse`. Cùng chủ, cùng request và nội dung trả 200 với dự án hiện tại, không phục hồi đè bản cũ. |
| `GET /api/screenplay-imports/{request_id}` | Tra cứu theo chủ đăng nhập và UUID. Trả ID dự án đã ghi hoặc 404 chung nếu không tìm thấy. Không tiết lộ bản thảo hay chủ khác. |
| `GET /api/projects/{project_id}/import-source` | Chỉ chủ dự án được đọc nguồn, bản đồ dòng và bản v1. Tải theo nhu cầu, `Cache-Control: no-store`. Không nhúng nguyên văn vào mọi phản hồi dự án. |

Dữ liệu POST gồm `request_id` UUIDv4, `schema_version`, `parser_version`, `format`, `raw_text`, `title`, `language`, `segments`, `decisions`, `reviewed` và `confirmed=true`. Mỗi segment có khoảng dòng, vai trò, phép biến đổi cho phép và liên kết khối/cảnh bằng chỉ số cục bộ. Những giá trị nhập tay như tên cảnh, tên người nói phải tách riêng. Không nhận project ID, provenance, bản lịch sử, nội dung khối tự do hoặc nguồn đã dựng sẵn từ client.

Ví dụ tối giản dùng làm fixture hợp đồng, kết quả là một cảnh và một câu thoại.

```json
{
  "request_id": "b52bfb52-99e0-4762-998a-c4f21acb5a38",
  "schema_version": 1,
  "parser_version": "1.0",
  "format": "text",
  "raw_text": "NỘI. BẾP – CHIỀU\n\nMẸ\nNgồi xuống ăn với mẹ đi.",
  "title": "Vải đầu mùa",
  "language": "vi",
  "segments": [
    {"from": 1, "to": 1, "role": "heading", "scene": 0},
    {"from": 2, "to": 2, "role": "blank"},
    {"from": 3, "to": 3, "role": "speaker", "scene": 0, "block": 0},
    {"from": 4, "to": 4, "role": "dialogue", "scene": 0, "block": 0}
  ],
  "decisions": [{"scene": 0, "action_from_dialogue": 0}],
  "reviewed": {
    "title": "Vải đầu mùa",
    "language": "vi",
    "scenes": [{
      "heading": "NỘI. BẾP – CHIỀU",
      "outline_title": "NỘI. BẾP – CHIỀU",
      "action": "Ngồi xuống ăn với mẹ đi.",
      "characters": "MẸ",
      "blocks": [{"kind": "dialogue", "speaker": "MẸ", "text": "Ngồi xuống ăn với mẹ đi."}]
    }]
  },
  "confirmed": true
}
```

Server dùng Pydantic strict, cấm trường lạ, kiểm schema version, thứ tự, phạm vi, độ phủ dòng, phép biến đổi, lý do bỏ khỏi bản in và nguồn gán tay. Tái dựng nội dung từ nguồn. Hai phía chạy chung fixture đầu vào và đầu ra chuẩn. Trường `reviewed` chứa cấu trúc tác giả vừa xem. Server so sánh từng giá trị với kết quả dựng lại từ nguồn và quyết định hợp lệ trước khi ghi. Nếu lệch, yêu cầu xem lại. Không tin cậy bản đối chiếu làm dữ liệu ghi.

**Giới hạn.** Đề xuất tối đa 1 MiB UTF-8, 200.000 ký tự nguồn, 20.000 dòng và 20.000 segment. Khóa thêm trần cho JSON sau serialize theo [request_body.py](../../../backend/app/api/request_body.py) và giới hạn triển khai thực tế. Không tăng hạn mức dùng chung. Áp dụng cùng cách đếm Unicode code point ở JS và Python. Kiểm mốc dưới, bằng và vượt giới hạn.

| Ràng buộc đang có | Cách xử lý |
|---|---|
| [ScreenplayEdit](../../../backend/app/api/schemas/screenplays.py) có 1–60 cảnh, tối đa 200 khối/cảnh, 1.000 khối và 200.000 ký tự tổng | Hiện số hiện tại và giới hạn, dẫn tới cảnh lỗi. Gợi ý gộp hoặc tách tài liệu. Không cắt nội dung ngầm. |
| Tiêu đề kịch bản từng cảnh 500 ký tự, mỗi khối 10.000, người nói 200 | Tên phim tối đa 200. Với heading 201–500, tác giả duyệt tên dàn cảnh ngắn riêng, giữ heading gốc trong editor. |
| [Scene](../../../backend/app/api/schemas/scenes.py) cho title 200, action 10.000, characters 2.000 | Nếu phần dẫn xuất quá dài, cho chỉnh nhãn hoặc nhập tóm tắt riêng, giữ toàn bộ khối gốc. |

Lỗi trả mã ổn định và vị trí dòng/cảnh, không phản chiếu nội dung. 401 yêu cầu đăng nhập lại đúng tài khoản, 409 khi dùng lại khóa với dữ liệu khác hoặc bản đối chiếu lệch, 413 vượt tải, 422 cấu trúc sai. Hết phiên sau khi gửi cần tra trạng thái trước. Chặn gửi song song, giữ một UUID cho một lần chốt, không tạo UUID mới khi timeout. Chỉ lưu mã theo tài khoản trong sessionStorage để tra lại sau F5, không lưu nội dung. Nếu 404 và bản gửi vẫn còn trong RAM, chỉ cho gửi lại cùng khóa và cùng dữ liệu. Nếu đã tải lại và mất nội dung, yêu cầu nhập lại nguồn sau khi đối soát trạng thái, không tự tạo dự án.

### 4.3. Dự án thật sau khi nhập

[Hợp đồng dự án](../../../backend/app/api/schemas/projects.py) yêu cầu `Screenplay.source_outline → SceneOutline.source → ScenePlanSource.draft`. [Bộ xuất PDF](../../../backend/app/application/screenplay_pdf.py) lấy tên phim từ chính draft nguồn. Tạo trực tiếp một cây dữ liệu hợp lệ trong backend. Không gọi tuần tự các API tạo dự án trống, tạo dàn cảnh, tạo kịch bản rồi mới lưu.

| Thành phần | Quy tắc dựng |
|---|---|
| ProjectResponse | ID mới, revision 0 theo create hiện hành, title đã duyệt, response_language vi/en. Idea để trống nếu tác giả chưa cung cấp. Không lấy toàn kịch bản làm brief. Không tạo lịch sử AI, câu trả lời, giới hạn hoặc thời lượng giả. |
| StoryDraft | Tên phim đã duyệt, logline trống. Một section **Mục lục cảnh đã nhập** gồm các tên cảnh theo thứ tự, purpose trống. Nếu mục lục vượt 10.000 ký tự thì chia theo ranh giới cảnh. Hiện rõ trên màn duyệt và nhãn nguồn. Đây là mục lục dẫn xuất, không gán thành lựa chọn nghệ thuật. |
| ScenePlanSource và SceneOutline | Snapshot độc lập của draft, `author_context` và ngôn ngữ đúng với project, version_id current, project_revision 0. Dàn cảnh v1, mỗi cảnh dùng tên đã duyệt, diễn tiến từ đoạn hành động đầu, danh sách người nói theo lần xuất hiện. Cảnh chỉ có thoại cho phép duyệt một trích đoạn thoại làm mô tả nguồn, hoặc tự điền mô tả. Các trường chủ đích để trống. |
| Screenplay | v1, source_revision 0, writing_language đã chọn, source_outline sao chép sâu. Tạo UUIDv4 trên server. Mỗi ScriptScene nối đúng một Scene qua source_scene_id, kể cả cảnh trùng tên. Khối chỉ nhận action/dialogue, thoại cần speaker. Không chèn mô tả dẫn xuất vào kịch bản. |
| Nguồn gốc | Đề xuất nhãn nguồn nhập ở cấp dự án và snapshot nguồn, có ID tham chiếu tới lần nhập. Trường dẫn xuất hoặc sao từ tệp dùng trạng thái chưa rõ tác giả hiện có với nhãn hiển thị theo nguồn nhập. Tên sửa tay mới mang nguồn người nhập. Không gán author_confirmed hàng loạt. Giữ nguồn đúng khi thay đổi và khôi phục. |

**Cổng tương thích bắt buộc.** Kiểm thao tác lưu bằng `ProjectUpdate`, `isProject`, `scene_handoff`, `scene_source_is_current`, `screenplay_source_is_current`, mở lại lịch sử và PDF với dự án nhập. Khi idea rỗng, [writing_targets](../../../backend/app/api/schemas/projects.py) có thể trả null dù đã có ngôn ngữ. Cho phép viết tay, lưu, đọc và xuất độc lập. Hướng dẫn bổ sung ý tưởng khi tác giả chủ động gọi tính năng cần brief. Không tự tạo ý tưởng hay tự chạy phân tích. Đảm bảo tour không đẩy người đang viết về bước đầu. Nếu các luồng hiện coi mục lục là Story Plan đã được tác giả duyệt, dừng phát hành và sửa cách phân biệt nguồn.

### 4.4. Bảo toàn khi lưu

- Thêm bảng SQLite riêng `screenplay_imports` gồm project_id duy nhất, phạm vi chủ, request_id, dấu nhận dạng payload, phiên bản, nguồn gốc, cấu trúc đã chốt, ánh xạ ID, bản v1 và thời điểm. Dùng phạm vi rõ cho local và Google, không dựa vào UNIQUE với NULL. Chỉ mục duy nhất theo phạm vi và request_id. Tạo bảng bổ sung có thể chạy lại, không sửa dữ liệu dự án cũ.
- Một giao dịch trên cùng kết nối ghi dự án và hồ sơ nhập. Thử lỗi giữa hai INSERT phải rollback cả hai. Đối soát cùng khóa trước khi tạo, kể cả tranh chấp hai tab. Không gọi hai phương thức tự mở giao dịch riêng. Gắn quyền từ request.state.owner_uid và kiểm lại quyền khi đọc. Không nhân bản raw_text vào phiên bản, trace, dataset, log, analytics hoặc PDF. Định nghĩa dọn nguồn cùng vòng đời xóa dự án, bao gồm công cụ quản trị nếu có.
- Giữ v1 đã chốt độc lập với việc gộp lịch sử autosave. Đọc v1, đưa v1 vào luồng chọn PDF và khôi phục hiện có qua một bản lịch sử có ID ổn định, tránh hiển thị hai v1 khi lần lưu đầu tạo checkpoint. Khôi phục luôn giữ bản hiện tại. Kiểm đổi tên phim sau khi xuất không làm đổi bản đã chọn.
- Trước khi gửi, gọi luồng `persist()` của dự án đang mở. Nếu lưu lỗi hoặc xung đột thì giữ toàn bộ bản duyệt và không POST. Dùng `openProject()` sau khi xác minh phản hồi và phiên hiện tại. Nếu tài khoản, dự án hoặc bản đang sửa đã thay đổi khi chờ, không chuyển màn hoặc ghi đè, cho mở dự án vừa tạo từ thư viện đúng tài khoản.

## 5. Lộ trình triển khai

Mỗi dòng là một PR dự kiến theo thứ tự vào `dev`. Ước tính gồm test và tài liệu. Giới hạn 499 dòng thêm + xóa mỗi PR. Nếu vượt thì tách tiếp tại ranh giới kiểm được. Các phần chưa đủ điều kiện nằm sau cờ tắt. Chưa tạo issue, nhánh hay PR trong bước lập kế hoạch. Khi bắt đầu từng PR, kiểm issue trùng, khóa SHA mới, bổ sung số issue và thân PR, chạy test đỏ đúng nguyên nhân rồi chạy lại để chứng minh xanh.

| PR / nhánh dự kiến | Phụ thuộc | Phạm vi và bằng chứng cần có | Dòng dự kiến |
|---|---|---|---|
| 1 · `feat/import-contract` | — | Khóa DTO, phép ánh xạ, mã lỗi, fixture JSON VI/EN dùng chung, giới hạn. Kiểm nhận mẫu và từ chối dữ liệu lạ. | 280–390 |
| 2 · `feat/import-text-parser` | 1 | Đọc và tách dòng, giữ dấu xuống dòng, tiêu đề VI/EN, hành động và thoại. So từng dòng với nhãn chuẩn. | 330–440 |
| 3 · `feat/import-fountain` | 2 | Tập con Fountain, lệnh ép định dạng, nội dung mơ hồ và ngoại lệ. Kiểm không rơi dòng. | 300–420 |
| 4 · `feat/import-review-state` | 3 | Tách/gộp, đổi vai trò, gán người nói, hoàn tác và vô hiệu xác nhận cũ. Kiểm thao tác liên tiếp. | 340–450 |
| 5 · `feat/import-validate` | 1, 4 | Backend dựng lại từng trường, kiểm bao phủ, cấm sửa lén, đối chiếu chính xác bản xem trước. | 320–450 |
| 6 · `feat/import-project` | 5 | Ánh xạ ProjectResponse, snapshot, provenance và ngôn ngữ. Kiểm luồng không brief, dàn cảnh chỉ thoại và xác thực qua frontend. | 340–460 |
| 7 · `feat/import-store` | 6 | Bảng phụ, giao dịch và chống trùng. Test DB cũ, tranh chấp, mất phản hồi và lỗi giữa hai lệnh ghi. | 310–430 |
| 8 · `feat/import-api` | 7 | Ba endpoint, cờ backend, kiểm chủ, lỗi có vị trí, 413 và giới hạn. Kiểm không gọi AI hoặc lộ bản thảo. | 320–440 |
| 9 · `feat/import-entry` | 4, 8 | Cờ UI, mở từ menu, dán/chọn tệp, hủy, giữ tour và focus. Dùng bản thử cách ly khi cờ tắt. | 300–420 |
| 10 · `feat/import-review` | 9 | Đối chiếu hai chiều, điều hướng lỗi, đổi loại, tách/gộp và sửa người nói. Kiểm IME và bàn phím. | 360–460 |
| 11 · `feat/import-confirm` | 10 | Xem bản chốt, lưu dự án cũ, POST, xử lý mất phản hồi, mở đúng cảnh. Kiểm phản hồi muộn và đổi tài khoản. | 330–450 |
| 12 · `feat/import-history` | 11 | Xem nguyên bản và v1, khôi phục, chọn PDF, nguồn nhập trên UI, xử lý tour và ngôn ngữ. | 330–450 |
| 13 · `feat/import-acceptance` | 12 | Kiểm đầu cuối desktop và mobile, lỗi, hồi quy, đo fixture và hướng dẫn bật/tắt. Không tự phát hành. | 300–440 |

**Dự toán sơ bộ** 14–22 ngày công cho một kỹ sư gồm lập trình, kiểm thử và sửa phát hiện, chưa kể chờ review, CI hoặc thử với người viết. Mốc 1 sau PR4 cho thử nhận diện và sửa bằng fixture. Mốc 2 sau PR8 kiểm giao dịch bằng API. Mốc 3 sau PR13 quyết định thử giới hạn. Chi phí API AI dự kiến 0 USD. Đánh giá lại dự toán sau PR4 theo số lỗi nhận diện thực tế.

## 6. Nghiệm thu và kiểm chứng giá trị

Các ngưỡng sau cần khóa trước khi đo. Chỉ dùng nguồn mẫu được phép. Tạo 24 mẫu có nhãn, chia đều Việt và Anh, mỗi ngôn ngữ có 4 văn bản chuẩn, 4 Fountain và 4 bản dán từ chat hoặc mơ hồ. Dùng 12 để phát triển, giữ riêng 12 để xác nhận, mỗi nhóm góp một nửa. Ghi phiên bản bộ ca, số dòng, số cảnh, số thoại và phán quyết mong đợi. Không tinh chỉnh trên tập giữ riêng.

| Mã | Ca bắt buộc | Kỳ vọng |
|---|---|---|
| A1 | Văn bản Việt có dấu, EN, CRLF, BOM, emoji, tên trùng, khoảng trắng và thoại nhiều dòng | Đọc lại nguồn bằng đúng chuỗi nhận, 100% dòng có vai trò. Không mất hoặc lặp nội dung. |
| A2 | Thoại không tên, chữ hoa là hành động, tên giống địa điểm, cảnh chỉ thoại, đoạn đầu không heading | Không gán nhầm âm thầm trong bộ mơ hồ. Chỉ chốt sau khi có quyết định hợp lệ. |
| A3 | Fountain ép định dạng, chỉ dẫn trong ngoặc, ghi chú, song thoại, Markdown và văn bản chứa HTML | Tập con được nhận diện. Mọi phần chưa hỗ trợ vẫn đọc được và có lựa chọn xử lý. Không chạy mã hoặc tự tải tài nguyên. |
| A4 | Tách/gộp, hoàn tác, đổi nguồn, quay lại sửa, hủy, dự án cũ chưa lưu, lỗi autosave | Không tạo dự án trước xác nhận, không gửi bản nhập trước khi duyệt. Bản đang viết giữ nguyên. |
| A5 | Giả ID, payload thừa, thiếu dòng, đổi reviewed, sai phiên bản, người dùng khác đọc, lỗi giữa hai INSERT | Từ chối an toàn. Không tạo dự án dở, không lộ văn bản qua lỗi hoặc log. |
| A6 | Nhấp đúp, cùng khóa hai tab, timeout sau commit, F5, đổi tài khoản, phản hồi muộn | Một dự án mỗi khóa và chủ. Tra lại đúng kết quả. Không mở sai dự án hoặc ghi đè bản đã chỉnh. |
| A7 | Nhập, sửa thoại, tự lưu, tải lại, khôi phục v1, tải PDF bản cũ và bản mới | Đúng tên phim, cảnh, người nói, chữ và thứ tự từng bản. Không có AI kể cả khi cấu hình provider bị tắt. |
| A8 | 60/61 cảnh, 200/201 khối mỗi cảnh, 1.000/1.001 khối, giới hạn chữ, tệp lỗi và đầu vào dài bất thường | Chấp nhận đúng biên hợp lệ, báo vị trí hoặc lý do khi vượt. Giao diện vẫn cho sửa, quay lại hoặc hủy. |
| A9 | Dự án cũ, khởi tạo mới, tour, quyền sở hữu, đọc và xuất khi tắt cờ | Không đổi dữ liệu cũ, dự án đã nhập vẫn mở, sửa và tải lại được. |

**Đo nhận diện trước khi chỉnh.** Trên nhóm chuẩn và Fountain được hỗ trợ, đề xuất F1 ranh giới cảnh ≥ 0,95 và F1 lượt thoại đúng tên + khoảng dòng ≥ 0,95 theo từng ngôn ngữ. Báo cả số đúng, sai, bỏ sót, tổng và số lần tác giả phải sửa. Nhóm mơ hồ chấm riêng theo nhãn yêu cầu xác nhận. Sau duyệt, mọi ca được nhận phải khớp 100% bản xem trước. Không dùng điểm trung bình để bỏ qua ca mất chữ hoặc ghi nhầm.

**Thử tính hữu ích.** Đề xuất thử với 5 người đã có kịch bản, xen kẽ thứ tự giữa nhập và chép thủ công hai bản tương đương. Đo từ mở bản đến khi sửa và lưu đúng câu thoại đầu. Ghi thời gian, lỗi sai người nói, số lần sửa, lời nhờ trợ giúp và khả năng tìm lại v1. Mốc thăm dò là 4/5 người tự hoàn tất, trung vị nhanh hơn cách chép tay ít nhất 30%. Chưa có kết quả, chưa tổ chức thử. Nếu nhận diện đạt mà người viết vẫn chậm, ưu tiên sửa màn duyệt trước khi thêm định dạng.

### Kiểm tra kỹ thuật khi triển khai

Dùng checkout cách ly không có tệp môi trường tự nạp, SQLite tạm mới, `PYTHON_DOTENV_DISABLED=1`. Xác minh đường dẫn DB, giữ fixture và tệp xuất ngoài dữ liệu thật. Với mỗi PR, thêm test và chạy đúng lệnh trước và sau sửa. Ghi lỗi hành vi, SHA, kết quả và bằng chứng đã lọc. Các tên test import bên dưới là tệp dự kiến.

- Trong backend, chạy `python -m pytest -q tests/test_screenplay_import*.py` và `python -m pytest -q tests/test_screenplays.py tests/test_screenplay_selection.py tests/test_screenplay_pdf.py tests/test_screenplay_revisions.py tests/test_project_ownership.py tests/test_draft_runs.py`. Bổ sung ca Google hai danh tính giả và lỗi ghi trên hai kết nối. Chạy toàn suite backend trước khi đề nghị bật.
- Trong frontend, chạy `pnpm typecheck && pnpm lint && pnpm test && pnpm build`, sau đó `git diff --check`. Test hợp đồng mới phải nằm trong danh sách suite thực sự chạy.
- Dùng [fixture Workspace](../../../backend/tests/ui_workspace_fixture.py) trên 8034 và frontend cách ly trên 3034. Đặt FIRSTFRAME_QA_DIRECTORY đúng thư mục fixture. Chạy `node tests/screenplay-import.browser.cjs`, `node tests/screenplay-history-restore-link.browser.cjs` và `pnpm run test:browser:screenplay-mobile`. Kiểm desktop, 320 × 568 và 390 px. Ghi số request, xác minh không gửi bản thảo khi xem trước và không gọi model. So PDF bằng trích chữ và kiểm trang hiển thị.

## 7. Bật thử, dừng và phục hồi

1. Mặc định tắt tạo mới bằng `FIRSTFRAME_SCREENPLAY_IMPORT` ở backend và ẩn điểm vào bằng `NEXT_PUBLIC_SCREENPLAY_IMPORT` tại build frontend. Tách cờ tạo mới khỏi quyền đọc, tra cứu và xuất bản đã lưu. Chỉ bật cho fixture local trước. Xác minh dung lượng, sao lưu và thử khôi phục trên bản sao DB giả lập.
2. Sau khi A1–A9 đạt và có số đo tập giữ riêng, đề xuất bật cho nhóm nhỏ đã được cấp quyền trên staging. Đếm lần bắt đầu, hủy, cảnh báo, sửa phân loại, xác nhận, mở lại và lỗi theo mã nếu có cơ chế đo phù hợp. Chỉ lưu số tổng hợp, không lưu tên phim, tên tệp, tên người nói hay trích đoạn.
3. Dừng mở rộng ngay khi có một lần mất nội dung, ghi trái xác nhận, trùng dự án cùng khóa, lộ nguồn, tải sai phiên bản hoặc can thiệp bản đang viết. Tắt POST trước, ẩn điểm vào, giữ bảng phụ và phiên bản đã tạo. Không khôi phục đè cơ sở dữ liệu đang có sửa mới. Khi cần lùi mã, dùng bản đọc được schema mới, kiểm đường lưu không làm rơi metadata.
4. Sau khi tắt, tra lại lần ghi chưa rõ, đối chiếu số bản, quyền, nội dung v1 và sửa mới. Mở dự án cũ, dự án nhập, thử lưu, tải PDF đã chọn và chạy lại ca gây lỗi. Chỉ đề xuất bật lại khi có bằng chứng phục hồi. Quyết định phát hành tách khỏi hoàn tất code.

## 8. Bật thử staging sau nghiệm thu · #892

PR 14 · `fix/import-staging` → `dev` từ `b6c86e54d10495dbadbfe61318755785efe1a369`, sau #887. Refs #892 vì cần xác minh sau merge. Dự kiến 120–230 dòng. Phạm vi chỉ là staging. Trước thay đổi, bản b6c86e54 qua kiểm HTTPS 200/200/401 nhưng không có ô dán trong build Workspace. Mốc kỹ thuật A1–A9 ở [báo cáo nghiệm thu](acceptance.md).

- Ghi cùng lựa chọn từ biến STAGING_SCREENPLAY_IMPORT vào build Next và backend. Kiểm bằng test workflow, Compose và probe với dữ liệu giả trước và sau thay đổi. Kiểm cả khi tắt và quay lại bản cũ chưa có hai cờ. Giữ nguyên xác thực, model, dữ liệu và production.
- Sau review và CI, đặt biến của Environment staging rồi squash. Chờ job Staging của đúng SHA trên dev, đối chiếu install, rollback, cờ backend, HTTPS, bản Workspace công khai và luồng import trên fixture. Không tạo bản thảo trong tài khoản thật khi kiểm tra.
- Dừng nếu cờ không khớp, mất xác thực, deploy hoặc probe lỗi. Dùng rollback sẵn có của installer khi probe thất bại. Để tắt sau khi đã bật, đặt biến false rồi chạy lại workflow của HEAD dev, kiểm cả hai cờ cùng đường đọc nguồn cũ, không xóa dữ liệu. Chỉ kết thúc issue khi có bằng chứng trên staging.

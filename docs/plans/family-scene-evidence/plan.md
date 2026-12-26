# Hành động và điểm dừng trong phim gia đình

Ngày 25/12/2026 · [#353](https://github.com/thomasMinh1995/firstframe-ai/issues/353) · Nền ban đầu `e4da84b84478ddc1ff902d4db16b6df0d5713f5e`.
Thực hiện 01 → 08. Mỗi nhánh xuất phát từ `origin/dev` sau khi PR trước đã squash. Ghi SHA thật trong thân PR khi mở. Một thay đổi quá 499 dòng thêm và xóa cần tách trước khi tiếp tục. Dùng Refs đến khi có đủ bằng chứng của issue, kể cả phần đọc diễn hoặc ảnh nếu có.

| Bước | Issue | Kết quả | Nhánh → dev | Dự toán dòng |
|---|---|---|---|---:|
| 01 | [#342](https://github.com/thomasMinh1995/firstframe-ai/issues/342) | Rà nguồn và dẫn chứng của 58 mốc trên sáu brief gia đình | `docs/audit-family-brief-requirements` | 150 |
| 02 | [#310](https://github.com/thomasMinh1995/firstframe-ai/issues/310) | Chuẩn hóa golden dataset gia đình v1.1 và bảo toàn bộ v1 | `docs/version-family-golden-briefs` | 200 |
| 03 | [#297](https://github.com/thomasMinh1995/firstframe-ai/issues/297) | Giữ yêu cầu từng cảnh từ brief qua Story Plan đến PDF | `fix/carry-scene-requirements-through-workflow` | 370 |
| 04 | [#800](https://github.com/thomasMinh1995/firstframe-ai/issues/800) | Gắn chủ thể, hành động và trạng thái với câu gốc trong dàn cảnh | `feat/structure-outline-actions` | 380 |
| 05 | [#725](https://github.com/thomasMinh1995/firstframe-ai/issues/725) | Kiểm đúng người, thứ tự hành động và trạng thái trước điểm dừng | `fix/verify-actions-before-scene-cuts` | 440 |
| 06 | [#801](https://github.com/thomasMinh1995/firstframe-ai/issues/801) | Đối chiếu nghĩa và dẫn chứng khi kiểm dàn cảnh trước Writer | `fix/ground-outline-review-in-scene-evidence` | 495 |
| 07 | [#802](https://github.com/thomasMinh1995/firstframe-ai/issues/802) | Chỉ giữ cảnh đã xác minh và kiểm lại điểm nối sau khi ghép | `fix/preserve-only-verified-scenes` | 499 |
| 08 | [#803](https://github.com/thomasMinh1995/firstframe-ai/issues/803) | Chỉ rõ lỗi từng cảnh trong lần tự sửa dàn cảnh | `fix/target-outline-repair-feedback` | 499 |

## Điều kiện kiểm

1. Đối chiếu 58 mốc và 13 cặp tự do/cấm với ý tưởng và ràng buộc. Giữ nguyên đáp án v1. Khi sinh mới chỉ áp dụng yêu cầu đã có ở nguồn và hệ quả cần thiết. Khi viết tiếp giữ thêm các quyết định đã duyệt. Tách mã dataset khỏi phiên bản phiếu và brief.
2. Kiểm đúng cảnh, người, vật, thứ tự kể cả đồng thời, trạng thái lúc cắt và phần để mở. Dẫn về câu thật ở đúng phiên bản. Dữ liệu tự khai của model chưa đủ làm bằng chứng. Dùng bộ kiểm ngữ nghĩa hiện có cho cách diễn đạt khó. Không thêm quy tắc theo tên phim hay tăng số lần gọi cho mọi cảnh.
3. Chỉ giữ cảnh có đủ bằng chứng đạt. Chỉ tự sửa một lần cho các lỗi đã xác minh. Khi chưa chắc, giữ quyền kiểm lại. Kiểm các điểm nối sau ghép và trước Writer. Tách lỗi dịch vụ khỏi sửa nội dung.
4. Hai PR tài liệu kiểm nguồn và đường dẫn, RED/GREEN không áp dụng. Với hành vi, thêm ví dụ độc lập, xác nhận đỏ đúng lý do trên nền trước khi sửa, chạy lại cùng lệnh và suite liên quan sau sửa. SQLite tạm, tắt dotenv. Từ frontend chạy `pnpm typecheck && pnpm lint && pnpm test && pnpm build && git diff --check`. Kiểm thêm mobile 320/390 px khi chạm luồng được bảo vệ. Tự review diff và kiểm CI trên đúng head trước khi squash.

## Sau 06 và 08

- Phát lại dữ liệu đã lưu của lượt 25 và 26, kiểm bản ghép và từng quyết định. Đối chiếu 12 mẫu hợp lệ và 32 mẫu sai của #704. Ghi số giữ nhầm, chặn nhầm và thiếu chứng cứ. Tách thử ngoại tuyến trên cùng ứng viên khỏi sinh mới.
- Mỗi mốc dùng đúng SHA dev đã deploy lên staging. Kiểm ứng dụng, prompt, hạn mức miễn phí, billing Gemini tắt, SQLite riêng và Langfuse trước khi sinh. Một nháp mới mỗi brief, đủ 6 ca, không góp ý tay. Dừng nếu SHA lệch, hết quota, lỗi lặp hoặc có rủi ro gửi trùng. Giữ bản dừng, chỉ phục hồi cùng nháp theo quy tắc của dịch vụ.
- Giữ Gemini Developer `gemini-3.5-flash-lite`, cấu hình của ứng dụng, timeout 180 giây, trần 16 lần gửi/ca, dự phòng 96 lần mỗi đợt. Lượt trước dùng 43–57 lần, khoảng 145–161 nghìn token trong 10–16 phút. Dự toán mỗi đợt khoảng 160 nghìn token, 20–35 phút nếu dịch vụ ổn định. Chỉ dùng quota miễn phí, chi phí hạ tầng tách riêng.
- Đích mỗi lần đo là 6/6 PDF đúng bản, 58/58 mốc v1, 13/13 điểm dừng (A/B 5/5 qua dàn cảnh, Writer, PDF), 120–180 giây/phim, không lặp thoại. Khớp 100% lượt gửi kể cả lỗi với Langfuse. Ghi bước lệch sớm nhất, thời lượng ước tính và diễn thử riêng. Đọc mạch truyện, chuyển biến quan hệ, thoại hoặc im lặng, nhịp kết và vị trí dẫn chứng.
- Dùng [metric v1](../../evaluations/screenplay-quality-rubric-v1/README.md) và [phiếu v1.1](../../evaluations/screenplay-quality-rubric-v1-1/README.md) trên cùng bản. Thiếu hồ sơ giữ nhãn chưa xác minh. Không trộn hai SHA, không thay điểm v1 bằng điểm mới. A/B là hồi quy QA riêng. Không dùng để viết prompt, test hay luật kiểm. Không mở mẫu độc lập #367. Giữ #385 nháp nếu chưa đạt.

## 01 · Rà nguồn

[Thân PR](pr-1-body.md) · [Đối chiếu hai lượt](../../evaluations/family-source-audit-25-26.md). Từ backend chạy `python -m pytest -q tests/test_metric_v1.py tests/test_metric_v1_1.py tests/test_golden_run_evidence.py`. Kiểm tái lập 12 phiếu, đếm 580 dòng, so nhãn và dẫn chứng ở 130 điểm dừng. Bàn giao bảng nguồn đã khóa cho 02.

## 02 · Chuẩn hóa golden dataset gia đình v1.1 và bảo toàn bộ v1

[Thân PR](pr-2-body.md) · Sau 01 trên `e397b6554`. Tách phiên bản bộ QA, brief và phiếu. Manifest v1.1 dẫn về tệp gốc, chỉ cho phép bốn trường brief vào đầu vào sinh. Theo quyết định ngày 25/12/2026, Huy giữ vạt áo là tùy sáng tác ở phiếu v1.1 từ brief, vẫn bắt buộc khi tiếp tục cảnh đã duyệt có chi tiết này. Giữ nguyên v1.

RED/GREEN không áp dụng cho tài liệu và manifest. Chạy `shasum -a 256 -c SHA256SUMS` và đoạn kiểm trong README của bộ v1.1. Đối chiếu số ca, dấu băm và thứ tự các trường. Chạy riêng hai phiếu trên cùng đầu ra.

## Mốc riêng sau 05

Chốt đúng SHA sau #725 và đo một lượt sáu nháp trên staging trước 06. Áp dụng quy trình, hạn mức và tiêu chí trên. Ghi riêng metric v1 và nguyên nhân chênh lệch theo nguồn. Không gộp số với hai lượt sau 06 và 08.

## 03 · Giữ yêu cầu từng cảnh từ brief qua Story Plan đến PDF

[Thân PR](pr-3-body.md) · Sau 02 trên `e03beee0b`. Chuyển yêu cầu có số cảnh qua Story Plan, dàn cảnh và Writer. Loại ví dụ và phần tùy chọn khỏi yêu cầu bắt buộc. Kiểm lại người, vật, cảnh và hành động sau khi sửa. Ghi mã băm nguồn tác giả để đối chiếu tới PDF.

RED trên nền 02 khi chạy `python -m pytest -q tests/test_frozen_author_trace.py tests/test_numbered_brief_handoff.py` có 41 trượt, 2 đạt. Thiếu mã băm và cảnh báo, lọt đổi người, vật hoặc đảo cảnh. GREEN 43/43 với cùng lệnh. Theo dõi cảnh báo khi không đủ căn cứ. Giữ riêng phép kiểm thiếu hành động và nguồn trích dẫn. Không gán số cảnh theo vị trí phần kể.

### 04 · [#800 và thân PR](pr-4-body.md)

Gắn người, việc, vật, vị trí, diễn tiến và trạng thái với đúng đoạn nguồn. Kiểm vai trò khi một người quan sát người khác hoặc thực hiện hai việc trong cùng câu. Giữ nguyên dữ liệu đã lưu, không đổi schema hay gọi thêm model. Đối chiếu NFC/NFD, mã khối, vị trí và bản gốc. Báo thiếu căn cứ nếu không xác định được chủ thể.

### 05 · [#725 và thân PR](pr-5-body.md)

Đối chiếu đúng người và trạng thái trong dàn cảnh, lúc ghép và trước khi sang Writer. Tách hướng di chuyển khỏi hành động đặt thật. Không coi trạng thái được nhắc lại lúc buông tay là thao tác đặt. Kiểm thời điểm vượt ngưỡng. So sánh quyết định trên nguồn đã lưu, giữ riêng các trường hợp thiếu chứng cứ. Đo sáu ca metric v1 riêng trên đúng SHA sau squash.

### 06 · [#801 và thân PR](pr-6-body.md)

Sau 05 trên `1f8e9eb4e`. Kiểm hành động đã xảy ra, lời nói, chủ thể thay đổi, sai vật, đúng mốc quá sớm và trích từ sai trường. Tách đạt, vi phạm, chưa xác định và không có quy tắc áp dụng. Dùng lại lượt kiểm dàn cảnh. Khi chờ tác giả, giữ riêng từng thay đổi đến lúc toàn bộ cảnh đủ căn cứ.

### 07 · [#802 và thân PR](pr-7-body.md)

Nền `1071098d1`. Sau khi đo thử hạ tầng, bỏ qua sinh mới ở 06 theo quyết định của chủ dự án vì thiếu hạn mức miễn phí. Không ghi điểm cho lượt chưa chạy. Ở 07, chỉ giữ cảnh đã kiểm trên đúng nguồn và vị trí, kiểm điểm nối sau ghép, từ chối khôi phục cảnh sai và giữ ID khi tiếp tục. Kiểm hai vai trao vật trước Writer. Đối chiếu 06 ngoại tuyến và dùng 05 làm mốc sinh gần nhất khi đo 08.

### 08 · [#803 và thân PR](pr-8-body.md)

Chỉ dùng một lần sửa nội dung cho cả dàn cảnh, kiểm lại các cảnh giữ và cảnh thay. Khóa SHA dev sau squash. Bước 06 bỏ lượt sinh do hạn mức theo yêu cầu, dùng đối chứng ngoại tuyến và lượt Staging 05. Đo riêng sáu ca 08 theo metric v1, đối chiếu Langfuse và PDF trước khi nhận bản sửa #725 tiếp theo. Giữ Gemini không gắn billing, không đổi quota. Giữ mở #803 đến khi có bằng chứng.

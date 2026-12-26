# Nghiệm thu Streaming UI · PR 25

[Issue #818](https://github.com/thomasMinh1995/firstframe-ai/issues/818) · [Kế hoạch](../plans/streaming-ui/pr-25-plan.md) · [Ma trận SI](streaming-interfaces-si05-2026-12-09.md)

**Giữ cờ tắt.** Thử trên ứng dụng tại `fe674e5586e4d1ef00302b12965b21e22d81a5bd` (#817). Mã kiểm thử ở `038dec515203e97410959a62804f2ade11c7e78e`, gồm phép đo meta riêng. PR này chỉ đổi kiểm thử, fixture và tài liệu. Dữ liệu Vải đầu mùa và SI-03, SQLite tạm, Node 24, Chrome 159, Python 3.14, build production trên máy QA. Tất cả lần gọi trong báo cáo dùng provider giả. Chưa đo chất lượng, token, phí, tải đồng thời trên dịch vụ hay chặng mạng tới model thật.

## Đo trước và sau

Mỗi ô là p50/p95 tính bằng ms, lấy mẫu gần nhất theo thứ hạng làm tròn lên. Chrome 1280 × 900, giảm chuyển động. Mỗi cấu hình và luồng bỏ một lượt làm nóng rồi đo 30 lượt. TTFE tính từ gửi tới sự kiện nghiệp vụ đầu tiên, bỏ meta và heartbeat. Mốc đọc là khung hình đầu thấy nội dung. Tổng tính tới kết quả cuối, có thể trước lúc mở vùng đọc. Độ trễ lưu → đọc dùng đồng hồ fixture hiệu chỉnh theo trung điểm GET.

### Lượt đầu trên SI-03

300/300 thành công, không lỗi, hủy hay thiếu mẫu. Một số bộ QA khác chạy cùng máy nên chưa thể quy biến động p95 cho giao thức. Cột gọi ghi p50/p95 giống nhau giữa hai cấu hình. Lượt đầu thống kê theo nhóm. Sau khi thêm kiểm tra trên từng mẫu, chạy lại một vòng đủ năm luồng mỗi cấu hình và kiểm riêng hai luồng dưới đây. Fixture SI dùng Writer đồng bộ, đo bản xem sớm riêng ở dưới.

| Luồng | TTFE v1 → v2 | Đọc v1 → v2 | Tổng v1 → v2 | Gọi |
|---|---|---|---|---|
| Story plan | 19,3/20,3 → 19,4/21 | 47,3/49,8 → 47,6/52,2 | 87,2/121,9 → 72,5/91,7 | 2/2 |
| Góp ý | 16,8/37,8 → 27,1/34,7 | 114,5/180,8 → 164,1/165,1 | 29,7/66,8 → 40,2/49,9 | 1/1 |
| Viết & sửa | 17,2/29,2 → 27/85,9 | 114/181,3 → 147,8/196 | 33,9/63,7 → 39,7/102,9 | 1/1 |
| Nháp 2 cảnh | 23,9/28,8 → 26,1/52,2 | 1936,9/1965,9 → 171,8/313,5 | 3090,6/3157,5 → 538,3/884,1 | 10/10 |
| Nháp 6 cảnh | 26,3/50 → 23/27,6 | 1938,1/2073,6 → 165,1/195 | 3117,6/3197,3 → 773,2/1276,6 | 14/14 |

Mốc dữ liệu sẵn sàng được ghi riêng trước lúc tác giả mở nội dung. P95 v1 → v2 theo thứ tự bảng là 21,4 → 25,4, 66,8 → 49,9, 63,7 → 102,9, 1587,2 → 189 và 1598,3 → 102,8 ms.

Với nháp, từ khi lưu Story plan đến lúc đọc, 2 cảnh giảm từ 1891,9/1925,9 xuống 119,1/147,8 và 6 cảnh từ 1891,4/1980,1 xuống 120/132,1. Trong bốn nhóm nháp, giá trị p95 lớn nhất của sai số ước tính bằng nửa thời gian khứ hồi GET là 5,3 ms. Cả hai đạt mục tiêu 1 giây và cải thiện trên 20% ở mốc đọc. P95 TTFE của nháp 2 cảnh và cả TTFE lẫn tổng của Viết & sửa vượt mức tăng cho phép 10%. Giữ lại kết quả này khi kiểm lại.

### Đo lại độc lập trên SI-03

Dừng các bộ QA khác. Tách hai bản build, chạy `node tests/stream-metrics.browser.cjs 30 writing,draft2` lần lượt với cờ tắt và bật. 120/120 lượt thành công, không lỗi, hủy hoặc thiếu mẫu. Mỗi lượt Viết & sửa đúng một lần gọi, mỗi nháp đúng 10.

| Luồng | TTFE v1 → v2 | Sẵn sàng v1 → v2 | Đọc v1 → v2 | Tổng v1 → v2 |
|---|---|---|---|---|
| Viết & sửa | 18,2/22 → 28/79,4 | 35,3/100 → 41,4/90,2 | 113,6/263,5 → 163,3/180,5 | 35,4/100,1 → 41,5/90,2 |
| Nháp 2 cảnh | 23,8/26 → 23,4/27,1 | 1557,6/1565 → 53,3/69,9 | 1963,9/1966,5 → 153,5/196,2 | 3093,9/3109,2 → 341,4/493,4 |

P95 TTFE nháp tăng 4,2%, đạt trong lần này. Lưu → đọc giảm từ 1920,7/1926,3 xuống 110,1/130,8 ms. P95 tổng của cả hai luồng đã trong giới hạn. **P95 TTFE Viết & sửa vẫn tăng 57,4 ms**, vượt 10%. Chưa đủ căn cứ xác định nguyên nhân. Cần đo riêng các bước trước sự kiện đầu với cùng dữ liệu trước khi đề xuất bật.

### Thời gian nhận meta

Đo riêng v2 bằng cách ghi thời điểm trình duyệt phân tích xong khung `meta` đầu tiên có sequence 0. Chỉ gắn bộ đo vào trang QA khi bật `SI_MEASURE_META=1`. Không gộp vào các lượt đo TTFE. 150/150 thành công, không hủy, lỗi hoặc thiếu mẫu. Số lần gọi từng lượt khớp bảng SI. P50/p95 lần lượt là Story plan 19,2/20,3 ms, Góp ý 21,9/24 ms, Viết & sửa 26,5/38 ms, nháp 2 cảnh 39,9/57,2 ms và 6 cảnh 40,9/58,3 ms. Nháp nhận meta khi mở luồng events sau khi tạo lượt. V1 không có khung này.

### Writer qua Caddy

Giữ phần cuối 650 ms trên cùng fixture. Một bản build yêu cầu v2, server lần lượt trả v1, v2 có preview hoặc cho dừng khi đang giữ. Đảo thứ tự sau mỗi vòng, nghỉ 5,1 giây giữa các lần bắt đầu, ngoài khoảng đo. Mỗi chế độ một vòng làm nóng và 30 mẫu. Cả 90 lượt có đúng một POST tạo và một lần gọi Writer. 60 hoàn tất, 30 dừng có chủ ý, không lỗi hoặc thiếu mẫu trong lần đo đầy đủ.

| Trạng thái | TTFE | Đọc | Tổng |
|---|---:|---:|---:|
| Hạ về v1, mở phương án ngay khi sẵn sàng | 20,1/31 | 902,6/922,9 | 697,5/708 |
| v2 đọc sớm trong Trợ lý | 29,2/51,9 | 53,6/72 | 712,5/727,9 |

P95 đến lúc đọc giảm 92,2% và tổng tăng 2,8%. **TTFE tăng 67,4%, chưa đạt**. Cách mở bản đọc khác nhau giữa hai chế độ, số liệu bao gồm thao tác hiển thị của người dùng. Từ Dừng đến khung hình báo đang dừng 8,7/15,5 ms, tối đa 15,9 ms. Từ Dừng qua xác nhận hủy 22,3/46,7 ms. Cả hai trong ngưỡng. Không suy ra độ trễ khi provider thật giữ kết nối.

### Các lượt loại khỏi bảng

- Cố ý dồn toàn bộ body ở client sau proxy làm mất khối đọc trước khi mở chặn. Bơm một lần gọi Writer thừa làm số gọi là 2 dù chỉ có một POST. Hai lệnh lỗi thoát khác 0 đúng vị trí. Bỏ lỗi, cùng bài thử đọc hai khối khi còn pending, đúng một cuộc gọi. Lỗi cấu hình local qua proxy trả 403 ban đầu không tính là bằng chứng đỏ.
- Phép đo không giãn cách dừng sau 12 yêu cầu của tài khoản giả, trùng hạn mức mỗi phút. Bổ sung kiểm HTTP và giãn cách, giữ nguyên hạn mức. Một lượt khác bị lẫn dữ liệu Hai tấm vé do helper mobile dùng cổng cố định. Xác minh trên SQLite tạm, bỏ cả lượt đó. Helper nay nhận địa chỉ từ bộ chạy và kiểm project trước khi gửi. Tại 3064/8064, từ 56/62 lên 62/62, không lẫn dữ liệu vào lần đo mới. Bỏ lần đo SI khởi động khi bộ khác chưa dừng. Không gộp mẫu từ các lượt dở.
- Bộ giả lập ngôn ngữ từng bỏ qua URL Làm rõ có query v2. So đường dẫn thay vì cả URL, giữ nguyên điều kiện nội dung và số POST. Cùng bài thử đạt 16 tổ hợp ở cả hai cấu hình.
- Bài smoke lịch sử `workspace-release.browser.cjs` hết thời gian chờ bấm Dự án mới. Luồng tiếp theo trong bài này cũng dùng xác nhận đã bỏ, xem [ghi nhận trước đây](m2-manual-scene-outline.md). Không tính bài này đạt. Cần cập nhật riêng trước khi dùng lại cho quyết định phát hành.

## Ma trận chức năng

| Hạng mục | Bằng chứng và giới hạn |
|---|---|
| 1. Xem sớm Viết & sửa | 18 tình huống trong `assistant-preview.browser.cjs`, gồm tách khối, thu hồi, mất mạng, đổi cảnh, đổi dự án và nguồn cũ. Khối chưa lưu không thể nhận. Kiểm đúng lời MẸ, áp dụng rồi hoàn tác và giữ bản chọn PDF. Chưa duyệt provider thật. |
| 2. Góp ý | `test_gemini_scene_review.py` và `progress.cjs` kiểm số đoạn đã đối chiếu, thứ tự, chống đếm trùng và loại tiến độ sai. Tiếp tục đợi lưu dù đã đủ đoạn. |
| 3. Dừng | `workspace-stop.browser.cjs` 10 ca v2, 6 ca hạ phiên bản. `assistant-stop.browser.cjs` 14 ca và 12 ca cũ ở VI/EN. Gồm Dừng sau khi chuyển cảnh, phản hồi hủy bị mất, yêu cầu mới mang mã mới, PDF còn mở được. |
| 4. Nháp | `draft-live.browser.cjs` 5/5, tối đa một GET nội dung đang đọc, chuyển polling khi 404, không báo xong khi chưa khớp bản cuối. Độ lệch vị trí dưới 0,8 px. Xem giới hạn TTFE ở trên. |
| 5. Giao thức | SI 16/16 v1 và 16/16 v2, gồm heartbeat, ngắt sau lưu, JSON lỗi, bỏ qua phản hồi muộn, hai tab và thử lại. Giữ các kiểm tra ranh giới byte, sequence và mã lượt trong bộ protocol. |
| 6. Tương tác | `stream-renderer.browser.cjs` ở 320/390/1280 px, 200 khối đúng thứ tự, bàn phím, theo dõi, chuyển ngôn ngữ, bỏ khung cũ. Tương phản chữ, viền và focus lần lượt 15,08, 4,27 và 6,47. |
| 7. Khôi phục | `stream-recovery.browser.cjs` 4/4 và ba ca bổ sung 3/3 theo [PR 24](https://github.com/thomasMinh1995/firstframe-ai/pull/817). Cắt sau khi lưu Viết & sửa hoặc Góp ý rồi tải lại, cắt cả phản hồi Dừng lẫn stream Story plan. Một POST tạo mỗi ca. Đọc đúng kết quả, không thay bản đang sửa. Quyền, hết hạn và mất lease kiểm riêng bằng pytest. |
| 8. Đo thời gian | Báo cả độ trễ giao diện, thời gian tổng, số gọi và các lượt không trọn vẹn. Chưa đủ bằng chứng mở rộng. |

### Diễn tập quay lui

`test_streaming_rollout.py` giữ Writer tại một khối và tạm hoãn worker nháp sau khi tiếp tục. Tắt lần lượt `FIRSTFRAME_SCREENPLAY_PREVIEW`, `FIRSTFRAME_DRAFT_RUN_EVENTS`, `FIRSTFRAME_STREAM_RECOVERY`, `FIRSTFRAME_ASSISTANT_STREAM_V2`. GET events mới trả 404, GET trạng thái, snapshot và candidate còn đọc được. Nhả hai lượt đã nhận. Đúng một lần Writer cho phương án, nháp hoàn tất với 3 lượt văn bản, 1 dàn cảnh, 2 viết, 4 đánh giá. Cả client yêu cầu v2 và client v1 đều nhận v1 cho lượt mới và thấy phương án cũ.

Khi quay lui ở giao diện, bỏ cờ preview, chuyển nháp sang polling, đặt `NEXT_PUBLIC_STREAM_RECOVERY=manual` để tra từng lượt rồi bỏ cờ v2 và build lại. Giữ GET đọc kết quả và dữ liệu chống trùng. Xác minh lượt cũ trước khi tác giả quyết định gửi yêu cầu mới. Không tự phát lại POST.

### Kiểm tra chung

- Backend đạt 9.535 ca, bỏ qua 1, có 7 cảnh báo Pydantic. Sau khi siết kiểm số lần gọi trong bài quay lui, chạy lại bốn adapter và bài quay lui, đạt 127/127. Ruff còn I001 ở phần import có sẵn của fixture xem trước.
- Frontend đạt typecheck, lint, 53 bộ kiểm, build và kiểm diff. Kiểm ngôn ngữ UI tại 320/390/1440 px, điều hướng bàn phím và giữ lựa chọn. Mỗi cấu hình đạt 16 tổ hợp ngôn ngữ sáng tác và giao diện.
- Mobile đạt 62/62 trên bản bật các cờ QA trừ khôi phục tự động. Dùng bản sao tạm thay cổng 3034/8034 bằng 3064/8064 cho bài này, xem trước và Dừng. Trên cổng chuẩn và cấu hình mặc định, lượt đầu đạt 61/62. Ca Góp ý ở 390 px hết thời gian chờ bấm Viết & sửa trước khi gửi. Chạy lại cả bộ với cùng giới hạn chờ đạt 62/62. Chưa xác định nguyên nhân lần hết giờ.

## Điều kiện riêng cho provider

Kiểm lại bằng transport giả. Số TTFT là lịch sử ở adapter, mỗi bên có 30 lượt hoàn tất và 30 lượt hủy, giữ đuôi 120 ms. Đây là thời gian tới nội dung đầu của fixture. Không so tốc độ model từ các con số này.

| Adapter | Ca đạt lần này | TTFT p50/p95 lịch sử (ms) | Trước khi đề nghị bật |
|---|---:|---:|---|
| [Ollama](https://github.com/thomasMinh1995/firstframe-ai/pull/769) | 24 | 40,25/138,15 | Kiểm model và schema thực, NDJSON, hủy kết nối và một POST khi bật `FIRSTFRAME_OLLAMA_STREAM` |
| [Gemini Developer](https://github.com/thomasMinh1995/firstframe-ai/pull/771) | 30 | 39,10/114,86 | `FIRSTFRAME_GEMINI_STREAM` và model trùng `FIRSTFRAME_GEMINI_PREVIEW_MODEL`, xác minh điều kiện kiểm duyệt trước khi hiện sớm |
| [Vertex AI](https://github.com/thomasMinh1995/firstframe-ai/pull/787) | 28 | 6,51/8,79 | `FIRSTFRAME_VERTEX_STREAM`, `FIRSTFRAME_VERTEX_PREVIEW_MODEL`, ADC, vùng, luồng qua proxy thật và quyền xem trước |
| [OpenAI Responses](https://github.com/thomasMinh1995/firstframe-ai/pull/788) | 44 | 7,04/12,22 | `FIRSTFRAME_OPENAI_STREAM`, SDK hỗ trợ đúng kiểu sự kiện, ngắt khi chờ header và xác minh không retry |

Giữ tắt cả bốn. Chỉ thử từng cờ với model, phiên bản SDK và đường truyền đã duyệt. Để trống tên model chưa xác minh. Giữ xác nhận áp dụng sau khi lưu và kiểm tra nguồn.

## Cách tái hiện

Dùng checkout sạch, không có tệp môi trường hoạt động. Đặt `PYTHON_DOTENV_DISABLED=1`, `AUTH_MODE=local`, dữ liệu tạm và Playwright với Chrome. Dừng từng fixture trước khi dùng lại cổng. Không dùng máy chủ ứng dụng của tác giả.

1. Từ backend, chạy `python -m pytest -q`. Có thể tách `python -m pytest -q tests/test_{ollama,gemini,vertex,openai}_stream.py tests/test_streaming_rollout.py` trong Bash. Từ frontend chạy `npm ci`, rồi `pnpm typecheck && pnpm lint && pnpm test && pnpm build && git diff --check`.
2. Theo SI-05, chạy `tests/streaming_acceptance_fixture.py` trên 8055, Next trên 3055 với `NEXT_PUBLIC_AUTH_MODE=local` và `NEXT_PUBLIC_API_BASE_URL=http://127.0.0.1:8055` lúc build. Chạy `node tests/streaming-acceptance.browser.cjs` không lọc, `node tests/stream-metrics.browser.cjs 30`. Bản đầu bỏ cờ tùy chọn. Bản sau bật các cờ bên dưới, build lại, chạy lại cả hai lệnh, đo riêng `SI_MEASURE_META=1 node tests/stream-metrics.browser.cjs 30` rồi chạy thêm `draft-live.browser.cjs`, `stream-recovery.browser.cjs`, `ui-language.browser.cjs` và `writing-language.browser.cjs` bằng Node. Đặt `TOUR_TEST_URL=http://127.0.0.1:3055` cho các bài ngôn ngữ.
3. Với `ui_workspace_fixture.py`, dùng 3034/8034 và đặt `FIRSTFRAME_QA_DIRECTORY` bằng directory mà fixture vừa in ra. Chạy `pnpm test:browser:screenplay-mobile`, `assistant-stop.browser.cjs`, `workspace-stop.browser.cjs`. Chạy `node tests/stream-renderer.browser.cjs <thư-mục-JS>` trỏ tới thư mục chứa SceneProgress.js sau khi biên dịch Workspace.tsx và các phụ thuộc như khi chạy test đơn vị. Khi thử server cũ, tắt `FIRSTFRAME_STORY_STREAM_V2`, `FIRSTFRAME_OUTLINE_STREAM_V2`, `FIRSTFRAME_ASSISTANT_STREAM_V2` và `FIRSTFRAME_STREAM_CANCEL`, thêm `--legacy` vào hai bộ Dừng. Đặt `NEXT_PUBLIC_STREAM_RECOVERY=false` khi build để kiểm Dừng và preview. Dùng `assistant_preview_fixture.py` riêng cho `assistant-preview.browser.cjs`.

```sh
# QA, chỉ áp dụng trong shell của fixture và bản build đang thử
export NEXT_PUBLIC_WORKSPACE_STREAM_V2=true NEXT_PUBLIC_ASSISTANT_STREAM_V2=true
export NEXT_PUBLIC_ASSISTANT_STOP=true NEXT_PUBLIC_SCREENPLAY_PREVIEW=true
export FIRSTFRAME_ASSISTANT_STREAM_V2=true FIRSTFRAME_STREAM_CANCEL=true
export FIRSTFRAME_SCREENPLAY_PREVIEW=true FIRSTFRAME_STREAM_BLOCKS=true FIRSTFRAME_STRUCTURED_STREAM=true
export NEXT_PUBLIC_DRAFT_RUN_EVENTS=true FIRSTFRAME_DRAFT_RUN_EVENTS=true
export NEXT_PUBLIC_ENABLE_UI_LANGUAGE=true NEXT_PUBLIC_STREAM_RECOVERY=true FIRSTFRAME_STREAM_RECOVERY=true
```

### Thử Caddy và lỗi giả

Dùng cặp 3034/8034 như trên. Dừng fixture Workspace. Đặt `TOUR_TEST_URL=http://127.0.0.1:3034` và `NEXT_PUBLIC_API_BASE_URL=http://127.0.0.1:8034` cho bộ chạy. Đặt `NEXT_PUBLIC_STREAM_RECOVERY=false` khi build cho bộ preview để kiểm cả đường kiểm tra thủ công cũ. Khởi động `python backend/tests/rollout_proxy_fixture.py` tại 8134. Fixture dùng danh tính giả, chỉ nhận token thử, lưu ở SQLite riêng. Đặt lại `FIRSTFRAME_QA_DIRECTORY` theo tiến trình mới. Chạy Caddy 2.11.9 bằng bản sao tạm của [Caddyfile](../../deploy/staging/Caddyfile). Tắt admin và auto_https. Giữ `flush_interval -1`, thay địa chỉ site bằng `http://127.0.0.1:8034`, cả hai upstream bằng `127.0.0.1:8134` để cả đường điều khiển fixture tới đúng máy chủ. Thêm `header_up Authorization "Bearer fixture-25"` trong reverse_proxy của API. Chỉ dùng cấu hình này trên loopback với fixture, không sửa file staging.

```sh
# Từ frontend, hai lệnh riêng đầu phải thoát khác 0 với đúng lý do
ROLLOUT_FAULT=buffer node tests/streaming-rollout.browser.cjs
ROLLOUT_FAULT=duplicate node tests/streaming-rollout.browser.cjs
# Đợi hết cửa sổ 60 giây sau hai ca lỗi, giữ hạn mức 12 yêu cầu/phút
node tests/streaming-rollout.browser.cjs 30
```

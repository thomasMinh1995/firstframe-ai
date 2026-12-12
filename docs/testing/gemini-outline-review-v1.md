# Gemini kiểm dàn cảnh trước khi đổi bộ kiểm

**Gemini trả 3/3 JSON đúng schema nhưng bỏ sót cả ba mẫu có lỗi.** Không có cảnh báo để dùng trước Writer. Kết quả âm tính chưa đủ để cho qua dàn cảnh. Cả ba trace đã khớp mã và số token. Lượt đo này giữ nguyên bộ kiểm trước #350.

Mốc của [#349](https://github.com/thomasMinh1995/firstframe-ai/issues/349) là [dev 69ff9df](https://github.com/thomasMinh1995/firstframe-ai/commit/69ff9df735a77fd8ac15422c8d9a95ebc0b9aad6). Đo riêng `outline_cut_review` trên ba yêu cầu đã lưu của [#343](outline-replay.md). Một mẫu thuộc ca A, hai ứng viên khác nhau thuộc cùng ca B. Đơn vị đếm là request. Không dùng kết quả này để suy ra tỷ lệ phim đạt, chất lượng Writer hay khả năng xuất PDF.

## Điều kiện đã cố định

- Bộ gia đình v1, brief v1, metric v1. SHA-256 tệp kiểm cuối `7597b806033aee759feeb1f3de531859a0fbeaffde1dcaff330e991e4193085c`. Giữ đầu vào nguyên byte, không tạo lại cảnh, không thêm phản hồi. Mẫu đối chứng ở máy QA, không tính vào ba yêu cầu.
- Model yêu cầu `gemini-3.5-flash-lite` qua Gemini Developer API, 180 giây, tối đa 1.024 token đầu ra. Không đặt nhiệt độ hay chế độ suy luận riêng. Mỗi mẫu dùng một tiến trình độc lập trên staging, một lần gửi tối đa. Provider của ứng dụng vẫn tắt. Project Gemini không gắn billing.
- Chỉ gửi prompt, dữ liệu hư cấu và schema của bước kiểm. Trước khi gọi, so giá trị đầu vào thực gửi, prompt có chỉ dẫn JSON, schema và timeout với bản lưu. Đối chiếu lại mã băm với Langfuse sau khi gọi. Giữ bản thô và phiếu đọc riêng ngoài Git.
- Bộ kiểm khớp [2c8ce77](https://github.com/thomasMinh1995/firstframe-ai/commit/2c8ce77d82d250b4ae7db57de4ababab3a4ff236) và 69ff9df. SHA-256 tổng hợp `ff950df6558dde7885e70fc6d30be91024c1d56bb1858339841f4505211e840e`. Băm UTF-8 của lớp `OutlineCutReview` lấy bằng `ast.get_source_segment`, ba tệp ứng dụng còn lại băm nguyên văn. Băm tiếp JSON tên module → hash hex, khóa theo thứ tự chữ cái, không khoảng trắng.

| Thành phần | SHA-256 |
|---|---|
| `scene_suggestions` | `faedf06a344ad81a70cec1988facb18ac2bb80ce68dfd4c8354929162d6f9d04` |
| `review_opposition` | `8fa82554da4c0ef71baa8373b059a9b86c53630a4f7f6fb24092c043044f7f2d` |
| `outline_cuts` | `6ae7b5ed156686bab3e3f00657dc64d3272fe69e596ee79d556199564ccc059b` |
| `screenplay_composition` | `4c6503626f0d714432b2af21ef40999a44e3016d34090d23c48517a8b2a856b5` |

| Mẫu | SHA-256 đầu vào |
|---|---|
| A-thu-lai | `23e0b481c24a095f90b281395c0c9737850592101d4e6bc507e7f48d8442fec6` |
| B-luot-1 | `8d51c91b726280d459b91f6505f2987e720205d0071f639f9982904fac5cec9c` |
| B-luot-2 | `f4e79fe886e8f9a2e10db7b548c2df2df64670b7b1cc1bf1a681c4fb01d13921` |

Cả ba có prompt `6495b21451647cf0c89058359449999909a542f5b01d32c976baab6554094002` và schema `67c98bfec364559c7fae650366d19d7528c8fcfcfa2b22fd9b5b50302feed5e1`. Tính bằng `scripts.outline_replay.request_hashes`. Hạn 180 giây được kế thừa khi trường timeout của request là null.

## Quy tắc đọc

1. Đọc JSON rồi thử nạp vào `OutlineCutReview`. Một phản hồi có thể đọc được về ý nhưng sai kiểu theo schema.
2. Đối chiếu từng cảnh với mốc đã lưu. Gắn kết quả đọc với SHA-256 của phản hồi. Chỉ tính phát hiện khi nêu đúng lỗi ở đúng cảnh. Bỏ sót tính theo mẫu có lỗi nhưng không phát hiện đúng. Một cảnh báo sai vừa là báo nhầm vừa có thể bỏ sót lỗi thật.
3. `grounded` là kết quả của `grounded_problem` ở mã nguồn trên. `actionable` đòi hỏi vừa đúng lỗi vừa qua kiểm dẫn chứng. Ghi chưa biết khi thiếu dữ liệu, tách khỏi kết quả sai.
4. Trước khi đo, rà lại nguồn B-luot-1. Mục thứ hai mô tả một hành động đúng ở cảnh hai. Loại khỏi danh sách lỗi trong bản QA riêng. Không thay request, schema hay logic. Chạy lại ngoại tuyến đủ 15 phiếu cũ, kết quả không đổi.

## Ba lần gọi ngày 12/12/2026

[Staging lần 2](https://github.com/thomasMinh1995/firstframe-ai/actions/runs/48991631845/job/150697959226) chạy đúng bản 69ff9df. Ba trace mới trong project riêng. Bảng dùng giờ Việt Nam. Mỗi liên kết mở đúng generation trong Langfuse, cần quyền project.

| Mẫu | Trace · giờ | HTTP | Thời gian bước | Token vào / ra / tổng | Ước tính trên Langfuse |
|---|---|---|---:|---:|---:|
| A-thu-lai | [22d3ee02 · 23:09:39](https://jp.cloud.langfuse.com/project/cmxk4p6gn00caad0jc3nncjfe/traces?filter=traceId%3Bstring%3B%3Bcontains%3B22d3ee02ba5c44cdbf8efad628572e0e&peek=c87d860452c10100&observation=c87d860452c10100&traceId=22d3ee02ba5c44cdbf8efad628572e0e&timestamp=2026-12-12T16%3A09%3A39.619Z) | 200 | 1271 ms | 1104 / 18 / 1122 | 0.000376 USD |
| B-luot-1 | [10c73e64 · 23:10:20](https://jp.cloud.langfuse.com/project/cmxk4p6gn00caad0jc3nncjfe/traces?filter=traceId%3Bstring%3B%3Bcontains%3B10c73e64b6504713add86635902338de&peek=99d013303e71dd9b&observation=99d013303e71dd9b&traceId=10c73e64b6504713add86635902338de&timestamp=2026-12-12T16%3A10%3A20.721Z) | 200 | 673 ms | 920 / 18 / 938 | 0.000321 USD |
| B-luot-2 | [06917e9b · 23:10:52](https://jp.cloud.langfuse.com/project/cmxk4p6gn00caad0jc3nncjfe/traces?filter=traceId%3Bstring%3B%3Bcontains%3B06917e9b54db48b28b1660e98ba2bdca&peek=10b0688986594ee8&observation=10b0688986594ee8&traceId=06917e9b54db48b28b1660e98ba2bdca&timestamp=2026-12-12T16%3A10%3A52.029Z) | 200 | 772 ms | 945 / 29 / 974 | 0.000356 USD |

Ba lần gửi, không gửi lại, không lỗi vận chuyển, không timeout. Tổng 2.969 token vào, 65 ra và 3.034 token tính chung. Tổng 0,001053 USD là giá ước tính hiển thị trên Langfuse. Billing Gemini tắt trước và sau lượt thử, phí API trên gói miễn phí là 0 USD. Không tính chi phí VM.

| Mẫu | JSON | Schema | Đúng lỗi | Bỏ sót | Báo nhầm | Qua kiểm dẫn chứng | Dùng được |
|---|---|---|---:|---:|---:|---:|---:|
| A-thu-lai | Đạt | Đạt | 0 | 1 | 0 | 0 | 0 |
| B-luot-1 | Đạt | Đạt | 0 | 1 | 0 | 0 | 0 |
| B-luot-2 | Đạt | Đạt | 0 | 1 | 0 | 0 | 0 |

- **A-thu-lai** có một thao tác bắt buộc bị thiếu trước hành động tiếp theo ở cảnh hai. Model không nêu lỗi.
- **B-luot-1** thiếu động tác dẫn đến trạng thái dừng ở cảnh một. Mốc cuối cảnh hai đúng. Model không nêu lỗi cảnh một.
- **B-luot-2** đưa thao tác của cảnh hai vào cảnh một rồi kể lại ở cảnh hai. Model không phát hiện việc sai thứ tự và lặp động tác.

Cả ba trường `problem` đều trống, `scene` bằng 0. Ở phạm vi đang đo, lần bỏ sót xuất hiện ngay trong phản hồi model. Bộ kiểm nhận phản hồi không có cảnh báo. Không có dẫn chứng đúng nào bị bộ kiểm loại ở ba lượt này. Phép thử giữ prompt và schema cố định nên chưa tách được ảnh hưởng riêng của chúng.

## Đối chiếu Langfuse với bản lưu

| Mẫu | SHA-256 phản hồi nguyên văn | Kiểm trace |
|---|---|---|
| A-thu-lai | `aaed1fe1bd3e6ca0a9def5d09b1e003c6c6f254480e4b460570ee92ef7617f64` | 5/5 |
| B-luot-1 | `aaed1fe1bd3e6ca0a9def5d09b1e003c6c6f254480e4b460570ee92ef7617f64` | 5/5 |
| B-luot-2 | `d4e0e200a2f530e1cbb41668f52dba5685e1d32742e3bfa4239d85cc8f4df42a` | 5/5 |

Mỗi trace có span cha `outline_proposal` và generation `outline_cut_review`, đúng môi trường, release, model và trạng thái. Khớp 15/15 mã băm của input, prompt, schema, văn bản trả về và kết quả sau phân tích. Số token khớp cả 9 trường. Không có nội dung input/output thô trong trace. Hai phản hồi giống hệt nhau ở A và B1 có input, trace và thời điểm khác nhau. Không ghép kết quả chỉ theo hash phản hồi.

Kết quả từng mẫu được chấm bằng [công cụ phát lại](outline-replay.md). Codex đối chiếu với các mốc của phiếu lưu trước. Chưa có hai người đọc độc lập xác nhận lại. Không có đối chứng sạch chạy thật, vì vậy 0 báo nhầm trên ba mẫu có lỗi chưa đo được tỷ lệ báo nhầm trên mẫu đúng.

## So với năm model đã lưu

Đã kiểm lại 15 phản hồi ở 2c8ce77 bằng cùng bộ chấm. Khớp 3 mã băm theo từng mẫu, cùng bộ kiểm và hạn 180 giây. Mỗi dòng có ba yêu cầu. Đếm mẫu có ít nhất một lỗi đúng, không tính tổng số lỗi trong phim.

| Model | JSON | Schema | Đúng lỗi | Bỏ sót | Báo nhầm | Qua kiểm dẫn chứng | Dùng được |
|---|---:|---:|---:|---:|---:|---:|---:|
| `gemini-3.5-flash-lite` | 3 | 3 | 0 | 3 | 0 | 0 | 0 |
| `gemma4:e4b-it-q4_K_M` | 3 | 0 | 1 | 2 | 0 | — | 0 |
| `qwen3.5:9b-q4_K_M` | 3 | 3 | 0 | 3 | 1 | 1 | 0 |
| `qwen2.5:7b` | 3 | 3 | 0 | 3 | 3 | 0 | 0 |
| `ministral-3:8b` | 3 | 3 | 0 | 3 | 3 | 0 | 0 |
| `gemma3:12b-it-q4_K_M` | 3 | 3 | 0 | 3 | 3 | 0 | 0 |

Dấu gạch ngang ở Gemma 4 nghĩa là cả ba phản hồi sai schema nên không thể chạy bước kiểm dẫn chứng.

- Cả năm dùng Ollama trên máy cục bộ. Hồ sơ lưu `num_ctx=16384`, `temperature=0.3`, `screenplay_review_temperature=0.0`. Tham số cuối thuộc khâu duyệt kịch bản. Với bốn model phát lại trên mỗi mẫu, có kiểm tra request, HTTP 200 và `stream=false`. Qwen 3.5 có `think=false`, không có byte suy luận. Các model khác không có bằng chứng đặt `think` riêng.
- Gemma 4 dùng phản hồi gốc, chỉ có cấu hình và bản lưu, thiếu dữ liệu vận chuyển độc lập. Một lỗi được nhận ra khi đọc, cả ba phản hồi trượt schema. Qwen 3.5 có một lần dẫn chứng qua bộ kiểm cho nhận định sai. Không model cũ nào đạt đồng thời cả hai yêu cầu.
- [Công cụ #344](https://github.com/thomasMinh1995/firstframe-ai/pull/380) đọc 18 hàng, ba nhóm riêng và giữ cả lỗi kỹ thuật. Với Gemini làm gốc, cả 15 cặp khác provider, môi trường, SHA ứng dụng và tham số. So cờ chấm trên cùng đề được, không quy mọi chênh lệch cho model. Không so chi phí hay tốc độ từ các số đo không đồng nhất.
- Thiếu trace riêng của bước này cho 15 lượt cũ. Không lấy trace của Story Plan thay thế. Không suy ra chi phí từ token, không bổ sung dữ liệu thiếu bằng cách gọi lại model.

## Điểm cần thử ở #350

Giữ bộ ba làm mốc. Kiểm riêng ba lỗi về cảnh, thứ tự và hành động phải dẫn đến điểm dừng. Thêm đối chứng cho trạng thái đang chờ, hành động chỉ mới chuẩn bị và cảnh đã dừng đúng. Đo đồng thời số lỗi bắt đúng, số cảnh báo sai và số cảnh báo có căn cứ. Nới điều kiện nhận trích dẫn riêng lẻ sẽ không sửa được trường hợp model không nêu vấn đề. Chưa đổi prompt, schema, bộ kiểm hay model mặc định ở PR này.

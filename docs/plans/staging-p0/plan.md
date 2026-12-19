# P0 · Từ cấu hình đến PDF trên staging

Base `dev` tại `f447f79e089362a3f1bd0c4dfd3a6565de1d529c` khi lập kế hoạch.
Ghi lại SHA thực tế trước mỗi PR. Chỉ tách nhánh phụ thuộc sau khi các PR tiền đề đã squash vào dev.
Mỗi dòng là một PR dự kiến. Tách nhỏ và bổ sung mẫu trước khi tổng dòng thêm và xóa vượt 499.

### #338 · QA trên dev `0a4d84a1de8ce01ff0ce681ab5b8ffa0b0241825`

Thử công cụ QA gửi đúng một trace hư cấu đến project Hobby Tokyo, đọc lại đúng ID và nhãn. So với lịch sử local trước và sau. Test `test_langfuse_setup.py` kiểm hành vi thiếu cấu hình, đích sai, dữ liệu đọc lại không đúng. Không sửa backend của #339. Hai test đỏ vì chưa có công cụ `scripts.langfuse_setup`. Sau sửa 2/2 đạt.

[PR #370](https://github.com/thomasMinh1995/firstframe-ai/pull/370) đạt 4/4 kiểm tra trên `676ae6b6e7341a1927f2b27148e3d2b411bc642a`. Đã gửi và đọc lại một trace hư cấu cùng ID, môi trường `staging` và hai nhãn `benchmark`, `qa-338`. Lịch sử local vẫn có 105 trace và 1.898 sự kiện, dấu kiểm không đổi. Cập nhật bằng chứng chỉ đổi tài liệu. Kiểm lại CI trước squash vào dev để mở #339.

[PR #370](https://github.com/thomasMinh1995/firstframe-ai/pull/370) đã squash vào dev ở `14cd07f3c8fabd3d6566877e12587aedc7441ca5` sau 4/4 kiểm tra trên `aae307a6c55abc943e514a7edb4cb4437478c541`. [PR #371](https://github.com/thomasMinh1995/firstframe-ai/pull/371) đã squash ở `9a1e0abaef00a9bef2ec5152615eac8e5d08409f` sau 4/4 kiểm tra trên `e031e18af3f95ed54558f00866aa1fa1bef22156`.

### #339 · Kết nối backend từ dev `9a1e0abaef00a9bef2ec5152615eac8e5d08409f`

- Nhánh `feat/connect-staging-backend-to-langfuse` → dev sau #337 và #338. Dự toán 475 dòng. Chỉ cấu hình SDK và lọc trên đường trace Story Plan đang có. Chưa mở dữ liệu toàn văn, đổi provider hoặc thêm bước sinh.
- Chạy `python -m pytest -q tests/test_langfuse_export.py` với DB tạm trước sửa. Dự kiến staging bỏ qua HTTPS và nhận nhầm loopback. Sau sửa kiểm origin, ID, SHA, phản hồi thô, lỗi, mã đánh dấu, tắt trace và mất kết nối mà vẫn có checkpoint.
- Chạy `bash deploy/staging/smoke.sh` với khóa giả và thử một trace hư cấu từ image qua HTTPS. Chỉ xác nhận khi đọc được đúng dữ liệu. Backend nhận khóa tại runtime, tách khỏi image, frontend và gói phát hành. Có thể đổi máy chủ qua cấu hình.

Ngày 12/12, trên dev có 5 lỗi và 10 ca đạt. Bổ sung ca kiểm dữ liệu đọc lại, 307 và nhãn chứa dấu thử. Sau sửa 18/18 đạt. Image `bf48703f5b90c97e76d2205097f7765e70b7c2f2` gửi một trace hư cấu tới Langfuse Tokyo, HTTP 200. Cả 4 bản ghi khớp ID, môi trường và release. Ba dấu thử đều vắng mặt ở dữ liệu gửi và dữ liệu đọc lại. Đã thu hồi khóa QA tạm. Xem [cách kiểm](../../../deploy/staging/README.md#trace-story-plan-từ-compose-339).

Rà [PR #373](https://github.com/thomasMinh1995/firstframe-ai/pull/373) ở `6384ee8b1688ddfe358cb6b017cb260bfe730be0`, 5/5 kiểm tra áp dụng đạt. Khi ghép với #347, kiểm thêm bộ lọc đếm token. Dự kiến có số đếm hợp lệ nhưng bị bỏ khi lọc. Giữ các số nguyên không âm đã biết, chặn chuỗi tùy ý và các khóa khác. Dự toán điều chỉnh 495 dòng. Trước sửa mất cả bốn số đếm. Sau sửa 19/19 đạt, 42/42 với các suite liên quan.

Ghép thử #339 ở `42ca364` với #347 ở `3c09a5c`. Dữ liệu lọc giữ đúng token và checkpoint nhưng mất hậu tố phiên bản model Gemini trong trace. Bổ sung kiểm số phiên bản so với model cấu hình và chặn chuỗi tùy ý trước khi cập nhật PR. Đồng bộ dev `5233e19fc6a28f9234ef4f664292e63c2c6bef58`. Trước sửa mất hậu tố số, sau sửa ca ghép và 20/20 kiểm riêng đạt. 43/43 với hồi quy. Bản cuối đạt 1.109 kiểm thử backend.

## #340 · Theo dõi từ brief tới PDF

Base dev `fe12c711c0eb0a235c76b5dc0467f1e912c9cefb`. [#373](https://github.com/thomasMinh1995/firstframe-ai/pull/373) cho #339 đã qua 5/5 trên `b8fbece742e7c060231d0a6e84b927510345f33b`, squash vào dev `34e979db11d1b16d0e63f74a735e9932d84dadeb`. Cùng base với #348 và không phụ thuộc Gemini.

- Nhánh `feat/trace-brief-to-pdf-workflow` → dev. Dự toán điều chỉnh từ 445 lên 495 dòng, gồm kiểm luồng thủ công, tự động và liên kết khi tiếp tục. Dùng SDK và chính sách lọc hiện có. Không thay đổi prompt, luật kiểm điểm dừng hoặc nội dung người dùng.
- Trước sửa chạy `python -m pytest -q tests/test_workflow_trace.py` trên dev. Dự kiến thiếu liên kết ngoài Story Plan. Kiểm mỗi lượt có mã riêng, giữ mã qua phản hồi nối tiếp, tác vụ nền, chọn bản và PDF. Không gom các lần tạo nháp khác nhau vào cùng một lượt.
- Kiểm làm rõ, plan, dàn cảnh, đầu ra trước và sau sửa, thử lại, kiểm điểm dừng, Writer và review từng cảnh, ảnh, bản áp dụng, ID chọn và SHA-256 PDF. Tách lỗi, chặn và kết quả đọc lại. Dùng hash thay nội dung trên staging, không gửi thông tin đăng nhập.
- Dùng fixture ứng dụng và SQLite tạm. Đối chiếu SDK, header và checkpoint khi tắt hoặc mất trace. Chạy backend, frontend, browser mobile 320/390 và rà thay đổi với GitHub. Đo chất lượng kịch bản và đối chiếu cả hồ sơ thuộc các bước sau #340.

- Kết quả cục bộ. Hai lỗi đúng dự kiến, sau sửa đạt 5/5. Đã khôi phục tương thích cho smoke #339. Backend 1.148 đạt và 1 bỏ qua, frontend và Compose đạt, mobile 48/48. Cả hai lượt qua SDK với OTLP cô lập có mã và hash khớp PDF. Sau khi loại thông báo tiến độ trùng, số quan sát lần lượt từ 93 xuống 31 và 60 xuống 30. Kiểm lại bên nhận trên bản staging sau khi triển khai.

## Thứ tự triển khai

| PR | Issue | Nhánh → dev | Chờ | Dòng | Kiểm trước sửa → nghiệm thu |
| --- | --- | --- | --- | ---: | --- |
| 1 | #337 | `chore/define-local-staging-benchmark-config` | — | 420 | `runtime_profiles` · Staging tự chọn Ollama → từ chối cấu hình ngầm, giữ login và lưu dự án |
| 2 | #338 | `infra/provision-staging-langfuse` | #337 | 140 | `langfuse_setup` · Chưa có project riêng → dùng Langfuse Cloud Hobby, gửi và đọc lại trace QA qua HTTPS, giữ lịch sử local |
| 3 | #339 | `feat/connect-staging-backend-to-langfuse` | #337, #338 | 475 | `langfuse_export` · SDK thiếu trong image → xác nhận HTTPS, lọc dữ liệu, đúng ID và SHA, chịu được lỗi exporter |
| 4 | #340 | `feat/trace-brief-to-pdf-workflow` | #339 | 445 | `workflow_trace` · Thiếu liên kết ngoài Plan → theo dõi cả luồng tự động và từng bước, gồm các lần thử lại |
| 5 | #341 | `qa/verify-trace-and-checkpoint-consistency` | #340 | 280 | `golden_run_evidence` · Đổi checkpoint hoặc PDF → phát hiện đúng sai lệch và ảnh thiếu |
| 6 | #342 | `evaluation/score-scene-continuity-metric-v1` | #341 | 390 | `metric_v1` · Thiếu dẫn chứng → chưa xác minh, mốc trượt không bị điểm nội dung che lấp |
| 7 | #343 | `qa/replay-outline-review-benchmark` | #342 | 305 | `outline_replay` · Ba request chưa lặp lại được trên staging → so hash, 180 giây và có mẫu âm tính |
| 8 | #344 | `feat/compare-benchmark-runs-by-stage` | #341, #342, #343 | 350 | `benchmark_diff` · So nhầm cấu hình → phân tách mốc, lỗi, thời gian, token và chi phí theo ca |
| 9 | #345 | `qa/verify-staging-access-and-recovery` | #337 | 245 | `staging_recovery` · Kiểm hai tài khoản cách ly và phục hồi SQLite trong thư mục khác, không thay dữ liệu thật |
| 10 | #346 | `qa/check-gemini-quota-and-schema` | #337 | 150 | `gemini_probe` · Chưa rõ quota → kiểm riêng Gemini bằng một yêu cầu hư cấu có schema trong ngân sách |
| 11 | #347 | `feat/add-gemini-structured-provider` | #346 | 445 | `gemini_provider` · Chưa hỗ trợ Gemini → giữ hợp đồng, lỗi schema, timeout và 429 |
| 12 | #348 | `infra/configure-gemini-on-staging` | #339, #345, #347 | 295 | `staging_gemini` · Chưa cấp cấu hình → thử khả dụng riêng, bảo vệ khóa, hạn mức và tắt được |
| 13 | #349 | `evaluation/compare-gemini-outline-review` | #343, #348 | 220 | `outline_replay` · Chưa có bản chuẩn Gemini → đo ba request trước #350, timeout 180 giây, đối chiếu cũ khi đủ bằng chứng |
| 14 | #350 | `fix/validate-scene-order-and-cut-evidence` | #349 | 440 | `outline_cut` · Báo nhầm hoặc bỏ sót → đúng cảnh, thứ tự, điểm dừng và trạng thái chưa xác minh |
| 15 | #351 | `fix/preserve-writer-context-and-duration` | #350 | 325 | `screenplay_context` · Cảnh ba A quá giới hạn → giữ các mốc và thời lượng 120, 150, 180 giây |
| 16 | #352 | `qa/verify-staging-brief-to-pdf` | #341, #345, #348, #351 | 300 | `staging_pdf` · Google Login → Chiếc khóa kéo → PDF tiếng Việt, kiểm trace, ID và bản đã chọn |
| 17 | #353 | `evaluation/benchmark-family-films-on-staging` | #342, #344, #352 | 335 | `family_benchmark` · Sáu lượt sinh mới → kiểm riêng 6 PDF, liền mạch A/B 5/5 từng bước và chất lượng theo metric v1 |

## Phạm vi đã chốt ngày 12/12/2026

- Sau #337, triển khai độc lập #338, #345 và #346. Cột Chờ quyết định thứ tự. Không cần tạo thêm lớp hạ tầng.
- #338 dùng project và khóa staging riêng trên Langfuse Cloud Hobby. Kiểm vùng, hạn mức miễn phí, phân quyền, thời gian truy cập và lưu, cách thu hồi khóa và nhãn benchmark. Không dựng VM mới.
- #339 cấu hình HTTPS qua `LANGFUSE_BASE_URL` ở backend, giữ local trên loopback. Dùng chuỗi giả để kiểm lọc cả lỗi và phản hồi thô trước khi gửi. Khi mất trace, API và checkpoint vẫn hoạt động, báo thiếu bằng chứng.
- #346 kiểm quota và chi phí theo project, model, quyền dùng dữ liệu, giới hạn và điều kiện dừng ngay sau #337. Không cần chờ #344.
- #349 giữ nguyên hash đầu vào, prompt, schema, bộ kiểm và timeout. Chấm JSON, schema, lỗi phát hiện, bỏ sót và dẫn chứng. Sau khi ba kết quả Gemini cùng SHA và tình trạng trace vào dev, mở #350. So năm model cũ khi tương đương, dùng #344 nếu có. Phần này không chặn #350.
- #353 giữ brief gốc, kiểm checksum, sinh mới Story Plan và dàn cảnh, không góp ý thủ công. Ghi lượt đầu và thử lại riêng. Kiểm đối chiếu PDF, trace, bản chọn, lỗi, độ trễ, token và chi phí. Tìm điểm lệch đầu tiên, kiểm 5/5 mốc ở dàn cảnh, Writer và PDF.
- Chấm riêng mở–thân–kết, chuyển biến quan hệ, thoại hoặc khoảng lặng, câu kết, nhịp và thời lượng diễn thử. Báo rõ phần trượt hoặc chưa xác minh. A/B đã dùng tinh chỉnh chỉ tính hồi quy, giữ kín ngoài Git. Hai ca độc lập mới thuộc #367.

### #345 · QA trên dev `0a4d84a1de8ce01ff0ce681ab5b8ffa0b0241825`

Kiểm hai tài khoản với SQLite tạm và PDF đã chọn sau restore. Test `test_staging_recovery.py` bổ sung tình huống ngoài các suite hiện có. Đối chiếu staging thật riêng, kiểm rollback và không thay dữ liệu thật. Test mới đã đạt trên dev với UID hư cấu. Không sửa runtime. Tổng 30/30 khi chạy thêm `tests/test_authentication.py tests/test_project_ownership.py tests/test_sqlite_recovery.py`. Lần đầu chỉ kiểm được thư viện vì QA-152 chưa có kịch bản.

Kế hoạch kiểm bổ sung ngày 12/12. Dùng giao diện QA tạm trên localhost đã được Firebase cho phép và các hàm đăng nhập FirstFrame gốc. Gọi HTTPS của staging cho duy nhất dự án mới QA-345. A lưu Story Plan thủ công, dàn cảnh, kịch bản, checkpoint và PDF. B thử đọc, ghi và lấy cùng PDF. A mở lại để so revision. Kiểm bản phục hồi trên VM bằng SQLite chỉ đọc ở nguồn. Không đổi cấu hình máy chủ, không đưa giao diện QA vào sản phẩm và không dùng kết quả này để chấm chất lượng sinh tự động.

Dự toán mới 325 dòng cho #345, gồm công cụ diễn tập chỉ đọc bằng thư viện chuẩn. Test đỏ dự kiến khi thiếu `scripts.staging_recovery`. Kiểm cả mẫu thiếu checkpoint, revision không khớp, nguồn không tồn tại và bản phục hồi thật. Chỉ nhận mẫu có tên bắt đầu bằng QA-345.

[PR #371](https://github.com/thomasMinh1995/firstframe-ai/pull/371) ở `3f898df359357226af5ba46e8d69dcd808d334f9` đã đạt 4/4 kiểm tra. Trên dev, hai kiểm thử mới trượt vì thiếu `scripts.staging_recovery`, một kiểm thử cũ đạt. Sau sửa 3/3 đạt, tổng 32/32 với ba suite liên quan. Đã kiểm A → B → A trên API staging. A tải PDF 37.493 byte. B nhận 404 khi đọc, sửa và tải cùng bản. A giữ revision 7, bản chọn và SHA-256 PDF. Bản phục hồi SQLite trên VM khớp dữ liệu gốc cùng hai mốc lưu thủ công. Đã kiểm cấu hình và image rollback, không đổi release. Đối chiếu checkpoint của lượt tự động với mock trong kiểm thử cách ly và với dữ liệu thật khi chạy #352.

## Kiểm chứng

- Với code, chạy `python -m pytest -q -k <tên kiểm trong bảng>` trong backend sau khi viết test. Chứng minh lỗi trước sửa trên SHA thực tế và chạy lại cùng test. Nếu chỉ nghiệm thu, lưu kết quả đo thực tế. Với tài liệu thuần, RED/GREEN không áp dụng.
- Mỗi PR chạy `pnpm typecheck && pnpm lint && pnpm test && pnpm build && git diff --check` ở frontend và bộ kiểm liên quan. Với luồng kịch bản, kiểm browser 320 và 390 px. Đối chiếu numstat, review thread, GitHub checks và head SHA.
- Không nạp tệp môi trường của repo. Dùng SQLite tạm và dữ liệu hư cấu, giữ bản ghi thật và khóa ngoài Git. Ghi evidence đã ẩn thông tin, ảnh tĩnh và GIF theo bước ở hồ sơ QA.
- Chạy thử hạ tầng đo bằng fixture trước khi có Gemini. Kiểm lại bằng model thật tại #352 và #353. Mỗi ca lưu riêng snapshot trước/sau sửa, trace đọc lại, kết quả metric v1, thời lượng diễn thử và PDF. Thiếu bằng chứng phải ghi rõ.
- Kiểm tra lại các thông số tương thích khi triển khai #338 và #346. Không mở dịch vụ trả phí nếu chưa có ngân sách được phê duyệt.

### #346 · QA trên dev `0a4d84a1de8ce01ff0ce681ab5b8ffa0b0241825`

Thử đúng một yêu cầu hư cấu kiểu `OutlineCutReview` với Gemini sau khi xác minh quyền và ngân sách. Test `test_gemini_probe.py` không gọi mạng, kiểm từ chối cấu hình thiếu, kết quả sai schema và lỗi 429. Không tích hợp provider của #347. Năm test đỏ vì chưa có `scripts.gemini_probe`. Sau sửa 5/5 đạt với phản hồi giả, gồm HTTP 429, sai schema và thiếu nội dung. Trên `firstframe-staging`, trang hạn mức hiển thị Free level nhưng mục Projects báo Prepayment required. Không dùng tín dụng VM. Bổ sung kiểm thử cho HTTP 402 để hướng dẫn dừng, kiểm tra billing và không tự gửi lại. Kiểm trên mã của PR ở `6f2ecba8bfe4eaa3567e3dee71c8b7abc49a696f` vì công cụ chưa có trên dev.

[PR #372](https://github.com/thomasMinh1995/firstframe-ai/pull/372) đạt 4/4 kiểm tra trên phiên bản trước. Test mới trượt vì chỉ báo mã 402, thiếu chỉ dẫn dừng. Sau sửa 6/6 đạt khi không gọi mạng. Cập nhật base lên `9a1e0abaef00a9bef2ec5152615eac8e5d08409f` sau #370 và #371, giữ nguyên công cụ. Ngày 12/12/2026, `firstframe-gemini-staging` có Gemini API, `billingEnabled=False` và Free level với 15 RPM, 250.000 TPM, 500 RPD cho `gemini-3.5-flash-lite`. Đã gửi đúng một yêu cầu hư cấu qua `probe` trên `64dd7d3a2965709aa04f4ee2f053d6303870884f`. HTTP 200, model trả về đúng ID, 1.298 ms, 52 token đầu vào và 59 đầu ra, tổng 111. Qua `OutlineCutReview`, trả cảnh 1, bắt đúng hành động “Mẹ mở cửa.” sau mốc đặt bút và qua `grounded_problem`. Chưa đo A/B, không gọi lại và giữ provider VM ở `disabled`.

### #347 · Adapter Gemini từ dev `5233e19fc6a28f9234ef4f664292e63c2c6bef58`

[PR #372](https://github.com/thomasMinh1995/firstframe-ai/pull/372) đã qua 4/4 kiểm tra ở `065919a57601b1521386c28eb97542c7b5ebfeaf`, squash vào dev ở `5233e19fc6a28f9234ef4f664292e63c2c6bef58`. #346 dùng hết ngân sách thử 1/1. Không có lượt gọi Gemini thật trong PR #347.

- Nhánh `feat/add-gemini-structured-provider` → dev sau #346. Dự toán 445 dòng. Chỉ chọn khi đặt `AI_PROVIDER=gemini`, bắt buộc model và khóa riêng. Giữ nguyên auto, disabled, cấu hình VM và giới hạn ngữ cảnh hiện có.
- Chạy `python -m pytest -q tests/test_gemini_provider.py` trước sửa. Dự kiến factory từ chối Gemini. Sau sửa, so request HTTP với instructions, input, schema, model và timeout từng bước. Xác thực bằng model Pydantic gốc. Chặn kết quả rỗng, sai, bị chặn hoặc bị cắt. Kiểm không gửi lại khi timeout, 402 hoặc 429.
- Đối chiếu provider, phiên bản model, ID phản hồi và số token với trace giả. Kiểm checkpoint Story Plan bằng SQLite tạm, tiếp tục sau lượt gọi chưa rõ kết quả, hồi quy OpenAI, Ollama và bộ kiểm giao diện. Ghép thử với #339 trong checkout QA riêng. Không cấp secret vào VM trước #348.

Kết quả ban đầu trên dev có 26/27 trượt. Auto vẫn chọn Ollama khi thiếu khóa OpenAI. Sau sửa 27/27 đạt. Kiểm bổ sung phát hiện prompt hoặc ứng viên báo bị chặn dù JSON hợp lệ. Đã xử lý và đạt 34/34 ca riêng, 182/182 với hồi quy và 1.123 kiểm thử backend. Ca ghép với #339 trượt khi mất hậu tố phiên bản model, đã sửa trên nhánh #339. Kiểm lại cho thấy đủ số token, SHA, ID, phiên bản, không có dữ liệu riêng và vẫn còn checkpoint sau lỗi 429 mô phỏng.

## PR 1 · #337

Chuẩn hóa lựa chọn cấu hình tại backend và Compose, giữ mặc định local. Staging cho phép tắt AI, giữ Google Login.
Benchmark yêu cầu phiên bản metric, bộ dữ liệu, model, provider và SHA rõ ràng. Kiểm các lỗi bằng giá trị hư cấu.

Kết quả trước khi mở PR trên checkout cách ly, dùng SQLite tạm và tắt tự nạp dotenv.

- `python -m pytest -q tests/test_runtime_profiles.py` lỗi 11/13 trên dev vì tự tìm dotenv, fallback provider và thiếu kiểm phiên bản. Sau sửa đạt 13/13.
- Backend đạt 1.078, bỏ qua 1. Frontend, browser mobile 48/48 và Compose smoke HTTPS đạt. Cập nhật tài liệu kế hoạch có RED/GREEN N/A. Kiểm liên kết, nhánh và phụ thuộc với GitHub.
- [PR #369](https://github.com/thomasMinh1995/firstframe-ai/pull/369) đã qua tự review và 5/5 kiểm tra áp dụng trên `24fb99ae43282e220b855b5ec3b17808baed0fdf`. Squash vào dev tại `0a4d84a1de8ce01ff0ce681ab5b8ffa0b0241825` ngày 12/12/2026. Tổng 467 dòng. [Deploy staging](https://github.com/thomasMinh1995/firstframe-ai/actions/runs/48950527157) đạt, đã kiểm hai image cùng SHA.

## #349 · Chốt bản chuẩn Gemini trước khi sửa bộ kiểm

Nhánh `evaluation/compare-gemini-outline-review` → dev tại `69ff9df735a77fd8ac15422c8d9a95ebc0b9aad6` sau [#379](https://github.com/thomasMinh1995/firstframe-ai/pull/379) và #348. Dự toán 220 dòng. PR đo và ghi nhận kết quả. RED/GREEN cho thay đổi hành vi ứng dụng không áp dụng. Dùng lại `scripts.outline_replay` và bộ kiểm tại SHA gốc.

- Đóng băng ba request A/B trước khi đo, giữ đúng chín mã băm đầu vào, prompt và schema, timeout 180 giây. Chỉ gửi dữ liệu của bước kiểm dàn cảnh. Đáp án, phiếu đọc và đối chứng nằm riêng trên máy QA. Chặn nếu billing bật hoặc sai phiên bản, project hay cấu hình. Không tự gửi lại.
- Chạy ba yêu cầu bằng Gemini trong tiến trình riêng, mỗi mẫu có một trace. Đọc lại metadata, đối chiếu SHA, mã băm, môi trường, model và số token. Ghi lỗi và bằng chứng thiếu. Không thay đổi provider của ứng dụng.
- Chấm ngoại tuyến với metric v1 cho từng phản hồi, đối chiếu năm model khi có đủ bằng chứng. Kiểm checksum, liên kết, hồi quy, frontend và mobile. Không đưa nội dung kiểm cuối, khóa hoặc đầu ra thô vào Git.

Đã chạy một lượt mỗi mẫu trên staging sau khi xử lý lỗi ổ chứa image đầy và triển khai lại đúng 69ff9df. JSON và schema 3/3, bắt đúng 0/3, bỏ sót 3/3. Khớp 15/15 mã băm và 9/9 trường token trên 3 trace. Dùng [#380](https://github.com/thomasMinh1995/firstframe-ai/pull/380) tại `53ca7f6` so lại 18 kết quả ngoại tuyến. Cả 15 cặp khác môi trường hay cấu hình, giữ riêng số liệu. Backend 1.251 đạt và 1 bỏ qua, nhóm liên quan 65/65, frontend 37 bộ, mobile 48/48. Đã kiểm từng liên kết trace. Xem [báo cáo](../../testing/gemini-outline-review-v1.md). Bộ kiểm giữ nguyên đến khi có quyết định về #350.

## #348 · Cấp cấu hình Gemini cho backend staging

Base dev `fe12c711c0eb0a235c76b5dc0467f1e912c9cefb` sau #339, #345 và #347. [#373](https://github.com/thomasMinh1995/firstframe-ai/pull/373) đạt 5/5 ở `b8fbece742e7c060231d0a6e84b927510345f33b`, squash `34e979db11d1b16d0e63f74a735e9932d84dadeb`. [#374](https://github.com/thomasMinh1995/firstframe-ai/pull/374) đạt 4/4 ở `6715daf296148ff329ae6ec95a5d0f4ab365d081`, squash vào base trên.

- Nhánh `infra/configure-gemini-on-staging` → dev. Dự toán điều chỉnh từ 295 lên 430 dòng để kiểm cả tiếp tục bản nháp, quyền đọc cấu hình và nhánh tắt. Giữ mặc định tắt. Project Gemini riêng, không gắn billing. Chỉ backend nhận khóa ở runtime sau khi build.
- Trước sửa chạy `python -m pytest -q tests/test_staging_gemini.py`. Dự kiến thiếu kiểm cấu hình riêng, timeout và giới hạn lượt. Giữ nguyên kiểm tra provider, Google Login, health và lưu checkpoint.
- Giới hạn số lần gửi, kể cả lần lỗi, và ngân sách token đầu ra theo lượt. Khi tiếp tục, dùng lại lịch sử gửi trong SQLite. Chặn trước khi đánh dấu đang gửi, không trừ thêm cho bản đã có. Kiểm 429, timeout, khóa thiếu và thao tác tắt.
- Chạy suite hồi quy backend, chuỗi frontend và `bash deploy/staging/smoke.sh` với khóa giả. Kiểm HTTPS, trace đúng release với dữ liệu hư cấu, quyền tệp và dấu thử trong image, log và gói phát hành. Không gửi thêm yêu cầu thật ngoài ngân sách được duyệt.

- Kết quả kiểm cục bộ trên mã ứng viên. 10 lỗi đúng dự kiến trên base. Ca triển khai bắt thêm lỗi Bash 3.2 chấp nhận cấu hình sai, đã yêu cầu thoát rõ ràng ở từng điều kiện. Sau sửa đạt 13/13, backend 1.156 đạt và 1 bỏ qua, frontend đạt, mobile 48/48. HTTPS Compose và kiểm image, log, gói cài đặt đạt. SDK với TLS cục bộ ghi 19 quan sát cùng trace, giữ checkpoint khi hết lượt. VM chạy dev ghi 4/4 quan sát mô phỏng, không gọi Gemini. Chưa bật provider thật trên VM.

## #341 · Kiểm từng checkpoint sau #340

Base dev `7ff03fe5c7da55fdb7d08f1d2e78cc79dd4d3d4f`, nhánh `qa/verify-trace-and-checkpoint-consistency` sau khi [#376](https://github.com/thomasMinh1995/firstframe-ai/pull/376) đã squash. Điều chỉnh dự toán lên 470 dòng để kiểm cả hai dạng lượt, đọc lại trace và giữ tương thích hồ sơ cũ.

- Chạy `python -m pytest -q tests/test_golden_run_evidence.py` trong backend cách ly. Trước sửa, cùng trace ID nhưng sai release, sai bước hoặc khác cảnh vẫn có thể được xem là đã xác minh.
- Kiểm ID lượt, ca, project và SHA cùng các mã băm của brief, plan, dàn cảnh, từng cảnh Writer, selection, ảnh và PDF. Báo riêng phần thiếu và sai lệch quan sát được sớm nhất. Thử khớp, sai phiên bản và thiếu trace. Không nạp đáp án riêng.
- Đối chiếu API trên SQLite tạm với SDK Langfuse và bộ nhận OTLP cách ly, gồm thao tác thủ công và nháp tiếp tục. Kiểm frontend, hồi quy backend và tổng dòng trước PR.

Kết quả #341 trên checkout riêng. Base có 3 ca cũ đạt và 25 ca hồi quy mới trượt, gồm việc chấp nhận nhầm release. Sau sửa đạt 28/28. Backend 1.186 đạt, một ca lịch sử bỏ qua. Frontend 37 bộ kiểm đạt và mobile 48/48. Kiểm SDK thật với bộ nhận OTLP cách ly và giả lập đọc hai trang. Hai luồng thủ công và tự động đều khớp 6/6 bước. Sai phiên bản được phát hiện ở Writer, thiếu trace để lại sáu bước chưa xác minh. Xem [hướng dẫn](../../testing/golden-run-evidence.md).

Tự review [#377](https://github.com/thomasMinh1995/firstframe-ai/pull/377) ở `1a16cc237fb1374f4c7e8dff71dc55d8a483eeb3` phát hiện hai vấn đề. Thiếu trace che mất sai phiên bản đã thấy tại chỗ và một ID quan sát có thể ghép vào hai bước. Hai kiểm thử mới đều đỏ trên bản đầu. Sau sửa đạt 30/30, hai luồng SDK vẫn khớp 6/6 và toàn bộ backend có 1.188 ca đạt, một ca lịch sử bỏ qua.

Kiểm thêm trường hợp mất cả ID lẫn tệp trace trên `1c7250b1942dc5b965ce38699359e7b5804f68d5`. Ca này thất bại trước sửa, sau sửa bộ riêng đạt 31/31 và backend đạt 1.189 ca. Sổ QA còn đủ nguồn giúp ghi nhận sai phiên bản ngay cả khi không thể xác minh trên Langfuse.

## #342 · Chấm từng mốc theo metric v1

[PR #377](https://github.com/thomasMinh1995/firstframe-ai/pull/377) đạt 4/4 kiểm tra ở `27cabb2cbdd9f843e659ec791da9e70d58932b2a`, squash vào dev tại `ae71d45c6a9ff0368b5b2169ace3bfdbe007eba1`. Cây tệp sau merge trùng bản được kiểm.

- Nhánh `evaluation/score-scene-continuity-metric-v1` → dev tại SHA trên. Điều chỉnh dự toán lên 499 dòng để kiểm cả trang PDF và thời lượng.
- Trước sửa chạy `python -m pytest -q tests/test_metric_v1.py` trong backend cách ly. Dự kiến thiếu công cụ chấm. Sau sửa, kiểm nguồn, thứ tự, người nói và khối vượt điểm dừng. Chỉ ghi đạt khi có dẫn chứng đúng bản. Chấm riêng kỹ thuật, liền mạch, bốn tiêu chí chất lượng và thời lượng đọc diễn thử.
- [#378](https://github.com/thomasMinh1995/firstframe-ai/pull/378) tại `ce6a590945a4c7f49c4c137cedd516b5f6482662` đã xử lý việc đảo thứ tự ở dàn cảnh và dẫn chứng trống. Tự review phát hiện thêm bốn ca thiếu mục hoặc khối khiến công cụ dừng. Đánh dấu bước đó chưa xác minh, giữ nhận xét ở các bước đủ dữ liệu. Kiểm thêm `bash deploy/staging/smoke.sh` với `scripts.workflow_readback --help`. Image cần có công cụ đọc trace để cấp dữ liệu cho phiếu. Chỉ chấm trên máy QA.

## #343 · Đánh giá lại riêng bước kiểm dàn cảnh

[PR #378](https://github.com/thomasMinh1995/firstframe-ai/pull/378) cho #342 đã qua tự review và 5/5 kiểm tra áp dụng ở `5a9073bf8f2d671bd356daa34a18ffdada88ab91`, squash vào dev tại `a0e0471db4c876a013ea5661e52a3c55f1446823`. Khớp cây tệp trước và sau squash. Lệnh đọc trace đã nằm trong image staging. Công cụ chấm và phiếu đọc ở máy QA.

- Nhánh `qa/replay-outline-review-benchmark` từ dev tại SHA trên. Dự toán điều chỉnh lên 480 dòng để tách kiểm nguồn, kiểm dẫn chứng, người chấm độc lập và mẫu đối chứng.
- Chạy `python -m pytest -q tests/test_outline_replay.py` trước khi thêm module. Dự kiến lỗi import. Khi có công cụ, kiểm chín mã băm gốc, thời hạn 180 giây, đúng cảnh và lỗi, trượt schema, báo sai và bộ kiểm dẫn chứng. Chặn trước khi gửi nếu một trong bốn mẫu sai.
- Chấm lại 15 phản hồi đã lưu ở máy QA, cấm kết nối mạng trong lượt phát lại. Thêm đối chứng hư cấu riêng với phản hồi mô phỏng. Không thay đổi yêu cầu đã lưu, quy tắc duyệt hay prompt. Giữ ba request A/B và đáp án thật ngoài Git. Chạy backend, chuỗi frontend và mobile trước khi mở PR.

Đã kiểm từ dev có 28 ca trượt do thiếu module. Bản thử đầu lọt trường QA nếu gói gốc chứa sẵn đáp án và đối chứng thiếu một số trường cảnh. Sau sửa, 28/28 ca riêng, 93/93 với metric và trace, 1.251 ca backend, 37 bộ frontend và 48/48 ca mobile đạt. Hai CLI với dữ liệu mẫu và bốn tình huống HTTP giả đều đạt. Phát lại ngoại tuyến khớp 15/15 kết quả đã lưu, 12 đúng schema và 0 cảnh báo vừa đúng lỗi vừa qua bộ kiểm. Chưa có kết quả model thật cho đối chứng.

## #344 · So sánh từng ca, bước và cấu hình

[PR #379](https://github.com/thomasMinh1995/firstframe-ai/pull/379) qua tự review và 4/4 kiểm tra trên `7488413c716a18963d42d05fd724796676243fc5`. Đã squash vào dev tại `69ff9df735a77fd8ac15422c8d9a95ebc0b9aad6` với cùng cây tệp. Nhánh `feat/compare-benchmark-runs-by-stage` tách từ SHA này. Dự toán điều chỉnh lên 470 dòng, gồm công cụ, hồi quy và hướng dẫn.

- Chạy `python -m pytest -q tests/test_benchmark_diff.py` trước sửa. Dự kiến thiếu module. Khi có công cụ, ghép mã ca, brief, dataset, metric và cấu hình. Tách nhóm lặp, nhóm thay một biến và nhóm không tương đương. Không cho phép khác biệt đầu vào bị che bởi tên model.
- Với hai lượt giống cấu hình và một lượt đổi đúng một biến, giữ cả lượt thất bại trong mẫu số. Kiểm theo công đoạn và model, mốc cắt, mức chất lượng, lỗi, lần thử, thời gian, token, chi phí, dữ liệu thiếu và cách truy ngược về phiếu, bản lưu, trace.
- Chạy CLI với hồ sơ hư cấu, kiểm tách biệt số không và số liệu thiếu, chạy lại toàn bộ backend, frontend và mobile. Giữ hồ sơ thật ngoài Git.

Tại SHA trên, 26 ca ban đầu gồm `test_three_runs_compare_stops_quality_and_cost_without_dropping_failure` trượt vì thiếu `scripts.benchmark_diff`. Khi tự review đã bổ sung 10 ca đỏ cho tham số theo bước, lỗi, phiếu lẫn mẫu, dữ liệu nhạy cảm và điểm chưa đủ căn cứ. Sau sửa đạt 36/36, tổng 101/101 với metric, replay và hồ sơ. Kiểm CLI trên ba lượt hư cấu chấm bằng metric v1, sáu bước, hai PDF. Writer đổi model bị timeout vẫn nằm trong 3/3 hàng. Thiếu một điểm, một đánh giá chất lượng, một tổng token và một chi phí. Đã chạy backend 1.287 đạt, bỏ qua một ca lịch sử, frontend 37 bộ và mobile 48/48. Xem [hướng dẫn](../../testing/benchmark-diff.md).

### #350 · fix/validate-scene-order-and-cut-evidence → dev
Sau #349, nền f1acb7c679a607dbeb3c7c6cb95a7fc1c49b3df9. Ngân sách 470 dòng.
1. RED với cảnh thiếu tiền đề, sai người, đảo thứ tự, lặp sớm và dẫn chứng sai.
2. Kiểm yêu cầu theo số cảnh trước Writer trên đề xuất, chỉnh sửa và tự động. Giữ bản duyệt.
3. Replay A/B và đối chứng, tách điểm reviewer khỏi kiểm bằng quy tắc, so hash Langfuse.
4. Chạy hồi quy backend, frontend, mobile và rà diff trước PR.

### P0 · 13/12 · sau #382
#382 đã qua CI 4/4 tại 7baa7cf, squash thành 177e3a991d8ec9966187d452c7510df1c9d9848c trên dev. Lượt QA tách biệt đạt 1/6 PDF. Không dùng kết quả này thay nghiệm thu mới.

1. Fix #351 · fix/preserve-writer-context-and-duration → dev · nền 177e3a991d8ec9966187d452c7510df1c9d9848c · 465 dòng. Khôi phục yêu cầu HTTP 400 từ checkpoint, kiểm hash với trace và tách lỗi schema khỏi giới hạn ngữ cảnh. RED với pytest tests/test_staging_writer_handoff.py, kiểm yêu cầu Gemini, kích thước trước/sau, giữ cảnh đạt khi sửa, đúng thứ tự và mỗi mốc chỉ một lần. GREEN cùng tests/test_writer_scene_budget.py tests/test_screenplay_duration.py và kiểm hồi quy. Kiểm 120/150/180 giây, giữ trạng thái vào cảnh ba và mốc tác giả.
2. QA #352 · qa/verify-staging-brief-to-pdf → dev · sau squash #351 và deploy SHA đã kiểm · 300 dòng. Dùng Google thường, Chiếc khóa kéo mới, không cứu bằng góp ý. So trace, bản chọn, PDF và bước lệch đầu. Ghi SHA nền mới khi bắt đầu. RED/GREEN N/A cho tài liệu nghiệm thu.
3. Đánh giá #353 · evaluation/benchmark-family-films-on-staging → dev · sau squash #352 · 335 dòng. Kiểm checksum, giữ A/B riêng như hồi quy. Sáu brief mới từ đầu với cùng cấu hình, không nhập gợi ý, lưu từng lần sửa. Báo riêng 6/6 PDF khớp, 5/5 mốc A/B ở từng bước, chất lượng metric v1 và ước lượng diễn thử khác thời lượng mục tiêu. Kiểm trace, lỗi, độ trễ, token và chi phí. RED/GREEN N/A cho báo cáo.

#### Bằng chứng #351
- RED trên 177e3a9 với 6 lỗi đầu của tests/test_staging_writer_handoff.py. Thêm hồi quy chủ thể, số lần, tiếng Việt, phản hồi nhiều lỗi. GREEN 121 kiểm tra tập trung và 1.315 backend, 1 bỏ qua. Frontend 37 bộ và mobile 48/48.
- Phục dựng đúng hash input, prompt, schema của yêu cầu Writer cảnh 2 bị HTTP 400. Gemini báo quá nhiều trạng thái. Chỉ bỏ maxItems của blocks trong responseJsonSchema cho HTTP 200, hợp lệ với Pydantic gốc. Khi tính thêm schema API, yêu cầu 12.704 byte giảm còn 7.514 sau thu gọn.
- Thử riêng A3 với dàn cảnh hồi quy và trạng thái nối dựng từ hành động kết trước đó. Request 3.412 byte, 50 giây mục tiêu, giữ âm đầu, Gemini trả HTTP 200 và đủ 5 mã diễn xuất. Đây là phép thử riêng, không thay lượt staging mới của #353. Không công bố brief hoặc mã trace riêng.
- Kiểm nhãn 120/150/180 giây qua PDF. Thời lượng diễn thử chỉ chấm khi có toàn bản theo #352 và #353.

[PR #383](https://github.com/thomasMinh1995/firstframe-ai/pull/383) · 4/4 kiểm tra trên cdaaac34027ae830a24a1e1ee6406e1891e3b6e9, 325 dòng đã đối chiếu với GitHub. Squash vào dev ở dcce5bc224ad89ea49161fc6aa04ab62f1384f0e.

### #352 · qa/verify-staging-brief-to-pdf → dev
Base dcce5bc224ad89ea49161fc6aa04ab62f1384f0e. Đã xác nhận bật Gemini tạm thời, không gắn billing, 24 lần gọi và 98.304 token đầu ra mỗi lượt. Xác nhận billing và SHA, đăng nhập Google thường qua HTTPS, tạo dự án mới với brief gốc, kiểm tiếp tục sau khi tải lại. Không góp ý hay thay cảnh. Ghi rõ điểm bị chặn nếu thiếu PDF. Đối chiếu trace đã lọc, checkpoint, thứ tự, người nói, điểm cắt và PDF tải qua giao diện. Khôi phục cấu hình tắt sau kiểm. Chỉ lưu chứng cứ đã ẩn danh vào Git. RED/GREEN N/A vì chỉ thêm tài liệu. Kiểm liên kết, pytest, frontend và mobile trước PR.

Kết quả [#352](../../testing/staging-352-brief-to-pdf.md) trên dcce5bc · Đã kiểm 6/6 bước và 15/15 khối PDF. Đạt mục tiêu kiểm qua giao diện, phát hiện một mốc trượt từ dàn cảnh và cảnh báo 429 ở bước góp ý cuối. Không lấy lượt này tính vào sáu ca #353. Kiểm riêng SHA, token, trình tự, ảnh chụp và GIF. Backend 1.315 đạt, 1 bỏ qua. Frontend 37 bộ và mobile 48/48 đạt.

Khi khôi phục cấu hình tắt, lần triển khai thứ hai đầy ổ hệ thống. Dọn 12 image của sáu SHA cũ, giữ bản hiện hành và dự phòng. Không xóa volume. Kiểm lại ba dịch vụ, SQLite ở chế độ chỉ đọc, bản chọn, HTTPS và việc tắt AI. Chạy lại job triển khai lỗi để xác nhận quy trình tự động trước squash.

[PR #384](https://github.com/thomasMinh1995/firstframe-ai/pull/384) · SHA f17334258f6a569a7eadf3cb944d4a22655dc52d đạt 4/4, 71 dòng và 3 tệp ảnh đã đối chiếu. Đã khôi phục triển khai tự động với Gemini tắt. Squash vào dev tại a9b0148e5b3e50bae71145ae366fbd8da5283960.

### #353 · evaluation/benchmark-family-films-on-staging → dev
Base a9b0148e5b3e50bae71145ae366fbd8da5283960. Dự toán 335 dòng. Tài liệu đánh giá, RED/GREEN N/A. Kiểm checksum hai tệp golden v1, bảo mật A/B và chạy 6 dự án mới tuần tự trong backend của đúng release, SQLite riêng. Mỗi ca dùng Gemini 3.5 Flash-Lite miễn phí, 180 giây, 24 yêu cầu, tối đa 4.096 token đầu ra từng lần. Cùng khoảng cách tối thiểu 4,5 giây giữa hai lần gửi như đợt 177e3a9, dừng ở lỗi hạn mức. Không can thiệp prompt, không đưa đáp án hay gợi ý cho model. Lưu từng lần tự sửa. AI của web vẫn tắt.

- Đối chiếu trace Langfuse với đầu vào, prompt, schema, các bản trung gian, phiên bản đã chọn và PDF. Kiểm đủ 6/6 PDF và 5/5 mốc hồi quy A/B ở từng bước.
- Đọc từng cảnh, chấm theo scripts.metric_v1 với dẫn chứng. Tách lỗi kỹ thuật, lệch mốc, thời lượng và bốn tiêu chí nội dung. Lưu phiếu và ảnh có định danh ngoài Git. Ghi rõ các bước chưa thể chấm.
- Kiểm pytest, frontend, mobile, liên kết, số dòng, chi tiết ảnh và CI GitHub. Chỉ mở PR nháp cho báo cáo.

Lượt chuẩn ngày 13/12/2026 có 6 trace, 34 yêu cầu và 6 lỗi HTTP 503 tại các bước khác nhau. Tách khỏi lỗi nội dung đã có trước đó. Năm lượt mới sau gián đoạn xác nhận Gemini trả UNAVAILABLE do nhu cầu cao. Chờ dịch vụ hồi phục rồi chạy thêm một đợt riêng cho chính năm ca đó. Dừng ở lỗi hạn mức, giữ nguyên cấu hình miễn phí và mọi kết quả. Không chạy lại B để tìm bản đẹp hơn. Giữ số liệu, phiếu đọc, thời lượng và mã trace riêng theo từng lần.

Sau đợt bổ sung 2 có thêm hai PDF. *Chậu húng qua ngưỡng cửa* cho thấy bộ thu bằng chứng không theo phần tiếp tục sau yêu cầu làm rõ. Tái hiện ngoại tuyến với mạng tắt, kiểm thiếu phiên bản trượt ở bộ thu cũ. Đặt cùng lớp ghi checkpoint cho phần tiếp tục của bộ chạy QA rồi kiểm lại đạt 13 lần lưu và đủ 3 cặp phiên bản. Không thay đổi mã FirstFrame. Giữ trạng thái chưa xác minh của lượt gốc. Đợt xác minh bộ thu chỉ chạy lại bốn ca còn thiếu liên kết kỹ thuật, gồm ba ca bị gián đoạn. Không chấm lại ca đã đủ bằng chứng để tìm điểm cao hơn.

#### Kết quả #353 · 13/12/2026

- [Biên bản và từng lần thử lại](../../evaluations/staging-family-films-2026-12-13.md) trên release a9b0148. Hai checksum trùng. Lượt chuẩn khớp 34/34 yêu cầu, 28 phản hồi có dữ liệu, 84 quan sát. Sáu lỗi 503, một PDF có 13/13 khối. Trong 13 điểm dừng toàn bộ, chỉ xác minh được hai ở PDF. A/B có 5/5 ở Story Plan, còn 2/5 xác minh ở mỗi bước dàn cảnh áp dụng, Writer và PDF. B sai hướng và thứ tự từ dàn cảnh. Ước tính 37–60 giây.
- Ba lần bổ sung tách riêng 5, 5 và 4 dự án. Đã qua Writer cảnh 2 của *Bát canh để phần* với HTTP 200 ở lần bổ sung cuối. A bị chặn hai lần tại dàn cảnh dù cả sáu yêu cầu trả 200. Phát lại ngoại tuyến xác định cảnh thiếu hành động và cảnh bị bắt sai vì cách diễn đạt. Cảnh 3 được giữ nguyên, chưa tới Writer. Không dùng điểm lần sau để bù lần trước.
- Tổng cộng 20 lượt, so 101 yêu cầu với 249 quan sát Langfuse, chấm lại bằng CLI v1 và phát lại ngoại tuyến từng lượt. Cả bốn kịch bản đủ bản đọc ước tính dưới 2 phút. *Chiếc cúc áo* và A chưa đủ bản đọc. Xác nhận lại Gemini không gắn billing, web tắt AI, không có khóa Gemini và Langfuse hoạt động. Dữ liệu QA có định danh giữ ngoài Git.
- Kiểm cục bộ trên checkout cách ly đạt 1.315 backend, bỏ qua một hợp đồng lịch sử. Frontend đạt 37 bộ, 48/48 kiểm tra mobile, kiểm kiểu, lint, build và so liên kết tài liệu. Giữ PR nháp, chưa đạt nghiệm thu kỹ thuật hoặc liền mạch, chưa thể chấm đủ chất lượng của sáu ca.

### #353 · Đo lại sau khi xử lý #356 và #357

Tiếp tục [#385](https://github.com/thomasMinh1995/firstframe-ai/pull/385) trên `evaluation/benchmark-family-films-on-staging` → `dev`. Bản nháp đầu `462958ecee97d5a1c771eef46b78d71b4effbe5b`. Đo riêng bảy đợt sau khi sửa ở `e920c03147eadfe8d9793490ce2e5e1e38e05455`, `34706294dd72610efe033ea3934c7d36a35b45e6`, `c10ace5d043fff44257c3da766f49ba75e8e48cb`, `201cfd2485f3b7602f51862bf3625351df16b102`, `b19b170087b08abab319d9a2cf28b9ef6523b754`, `03b988b0d74db555b6a3a431be62f67e95a814f8` và `7b1e6f72f321e9f93b70603dd10c83ddf0604928`. Dự toán cập nhật cho cả PR 476 dòng. RED/GREEN N/A vì chỉ cập nhật tài liệu và bằng chứng.

- Theo [kế hoạch sửa lỗi P0](../staging-screenplay-reliability/plan.md). Giữ nguyên kết quả lượt đầu và tất cả lượt bổ sung. Tách lần chạy lại theo SHA. Không dùng kết quả mới để điền vào phiếu cũ.
- Dùng sáu brief của v1, mô hình và giới hạn cũ. Không góp ý hay chọn lại kết quả thủ công. Cho phép tiếp tục từ bản đã lưu khi Gemini xác nhận 503. Kiểm mã băm trước và sau, số lần gọi, lỗi và phần dùng lại. Dừng nếu gặp 429 hoặc chưa xác định được lần gọi có thành công.
- Kiểm từng dàn cảnh, gồm bản sinh, sửa tự động và áp dụng. So từng cảnh với bản áp dụng sau cùng. Ghép cùng trace, SHA, bản Writer, bản chọn và PDF. Ghi rõ trường hợp chưa đủ nguồn.
- Chấm ba phần của v1 theo [phiếu đã khóa](../../evaluations/screenplay-quality-rubric-v1/README.md). Giữ ngưỡng 6/6 PDF khớp và A/B 5/5 mốc từng chặng bắt buộc. Đo thoại bằng giọng đọc tiếng Việt, ước tính cả thao tác và khoảng nghỉ, tách thời gian đọc với độ trễ hệ thống. A/B là ca hồi quy, giữ đáp án và bản gốc ngoài Git.
- Kiểm lại liên kết, ảnh, GIF, dữ liệu nhạy cảm và tổng số dòng. Chạy bộ kiểm thử trên phiên bản tương ứng. Chờ CI đầu nhánh mới và giữ nháp nếu chưa đủ điều kiện.

- Nền sau [#402](https://github.com/thomasMinh1995/firstframe-ai/pull/402) là `b19b170087b08abab319d9a2cf28b9ef6523b754`. Đã kiểm mã băm hai tệp, sáu brief và trình chạy. Chỉ cập nhật mã phiên bản và thư mục đợt mới so với lần đo trên #399. Giữ lệnh đọc lại các phiếu cũ để đối chiếu toàn bộ 30 lượt.
- Kiểm trên checkout nhánh báo cáo sau khi đồng bộ dev. Đạt 2.451 kiểm thử backend, bỏ qua một ca lịch sử và có bảy cảnh báo. Đạt 37 bộ frontend, kiểm kiểu, lint, build cùng 48/48 kiểm tra hai cỡ màn hình. Không nạp tệp môi trường. Dữ liệu và ảnh có định danh được giữ riêng.

#### Kiểm sau khi sửa vai và lời xin

- Sau [#403](https://github.com/thomasMinh1995/firstframe-ai/pull/403) tại `03b988b0d74db555b6a3a431be62f67e95a814f8`, đối chiếu SHA được triển khai và tên dự án trước khi đo. Giữ nguyên model, hạn mức và tập ca. Rà lại 36 dự án trên sáu bản, không dùng phát lại ngoại tuyến để chấm. Không chỉnh tay đầu ra. Công bố số liệu tổng hợp, giữ tệp lần chạy có định danh, bản chọn, âm thanh và trace trong hồ sơ QA.
- Kiểm lại liên kết cũ tại đúng SHA của lượt chuẩn. Các tham chiếu đến bước bị lệch đầu tiên dùng thứ tự mục, câu và khối trên bản gốc. Không tính thiếu tệp như đạt hoặc trượt một mốc chưa quan sát được.

#### Kiểm sau khi thống nhất cách so dấu tiếng Việt

- Dự kiến đo thêm sáu ca mới trên [#404](https://github.com/thomasMinh1995/firstframe-ai/pull/404) tại `7b1e6f72f321e9f93b70603dd10c83ddf0604928`. Trước khi gửi, đối chiếu bản triển khai, mã băm, tài khoản dự án, tình trạng billing và cùng giới hạn miễn phí. Dùng lại cách kiểm ở trên.
- Đọc lại 40 phiếu trên bảy bản sau sửa và giữ từng đợt tách biệt. Xác nhận kết quả cổng kiểm cũ và mới bằng cùng dữ liệu khi cần tìm nguyên nhân. Đánh giá lượt mới trên đúng đầu ra staging. Không bù điểm giữa các lượt.
- Kết quả có 36 lượt trên sáu bản đủ bộ và bốn lượt trên `7b1e6f7`. HTTP 429 dừng ở bước sinh dàn cảnh ca 4, A/B chưa bắt đầu. Không tự gửi lại hoặc đổi provider. Tiếp tục theo [biên bản](../../evaluations/staging-family-films-2026-12-13.md#đợt-bảy-trên-7b1e6f7) khi còn hạn mức.
- Trên checkout báo cáo đã đồng bộ dev, backend đạt 2.545, bỏ qua một kiểm thử lịch sử, bảy cảnh báo. Frontend đạt kiểm kiểu, lint, 37 bộ và build. Trình duyệt ở 320 và 390 px đạt 48/48. Giữ [#385](https://github.com/thomasMinh1995/firstframe-ai/pull/385) nháp, chưa nghiệm thu.

# P0 · Từ cấu hình đến PDF trên staging

Base `dev` tại `f447f79e089362a3f1bd0c4dfd3a6565de1d529c` khi lập kế hoạch.
Ghi lại SHA thực tế trước mỗi PR. Chỉ tách nhánh phụ thuộc sau khi các PR tiền đề đã squash vào dev.
Mỗi dòng là một PR dự kiến. Tách nhỏ và bổ sung mẫu trước khi tổng dòng thêm và xóa vượt 499.

## Thứ tự triển khai

| PR | Issue | Nhánh → dev | Chờ | Dòng | Kiểm trước sửa → nghiệm thu |
| --- | --- | --- | --- | ---: | --- |
| 1 | #337 | `chore/define-local-staging-benchmark-config` | — | 420 | `runtime_profiles` · Staging tự chọn Ollama → từ chối cấu hình ngầm, giữ login và lưu dự án |
| 2 | #338 | `infra/provision-staging-langfuse` | #337 | 140 | `langfuse_setup` · Chưa có project riêng → dùng Langfuse Cloud Hobby, gửi và đọc lại trace QA qua HTTPS, giữ lịch sử local |
| 3 | #339 | `feat/connect-staging-backend-to-langfuse` | #337, #338 | 325 | `langfuse_export` · SDK thiếu trong image → xác nhận HTTPS, lọc dữ liệu, đúng ID và SHA, chịu được lỗi exporter |
| 4 | #340 | `feat/trace-brief-to-pdf-workflow` | #339 | 445 | `workflow_trace` · Thiếu liên kết ngoài Plan → theo dõi cả luồng tự động và từng bước, gồm các lần thử lại |
| 5 | #341 | `qa/verify-trace-and-checkpoint-consistency` | #340 | 280 | `golden_run_evidence` · Đổi checkpoint hoặc PDF → phát hiện đúng sai lệch và ảnh thiếu |
| 6 | #342 | `evaluation/score-scene-continuity-metric-v1` | #341 | 390 | `metric_v1` · Thiếu dẫn chứng → chưa xác minh, mốc trượt không bị điểm nội dung che lấp |
| 7 | #343 | `qa/replay-outline-review-benchmark` | #342 | 305 | `outline_replay` · Ba request chưa lặp lại được trên staging → so hash, 180 giây và có mẫu âm tính |
| 8 | #344 | `feat/compare-benchmark-runs-by-stage` | #341, #342, #343 | 350 | `benchmark_diff` · So nhầm cấu hình → phân tách mốc, lỗi, thời gian, token và chi phí theo ca |
| 9 | #345 | `qa/verify-staging-access-and-recovery` | #337 | 245 | `staging_recovery` · Kiểm hai tài khoản cách ly và phục hồi SQLite trong thư mục khác, không thay dữ liệu thật |
| 10 | #346 | `qa/check-gemini-quota-and-schema` | #337 | 150 | `gemini_probe` · Chưa rõ quota → kiểm riêng Gemini bằng một yêu cầu hư cấu có schema trong ngân sách |
| 11 | #347 | `feat/add-gemini-structured-provider` | #346 | 365 | `gemini_provider` · Chưa hỗ trợ Gemini → giữ hợp đồng, lỗi schema, timeout và 429 |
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

Kiểm hai tài khoản với SQLite tạm và PDF đã chọn sau restore. Test `test_staging_recovery.py` bổ sung tình huống ngoài các suite hiện có. Đối chiếu staging thật riêng, kiểm rollback và không thay dữ liệu thật. Test mới đã đạt trên dev với UID hư cấu. Không sửa runtime. Tổng 30/30 khi chạy thêm `tests/test_authentication.py tests/test_project_ownership.py tests/test_sqlite_recovery.py`. Với cùng URL thư viện, B không thấy dự án của A. Cần xác minh quyền sửa và tải PDF trực tiếp bằng hai tài khoản thật, cùng khôi phục checkpoint trên VM. SQLite staging hiện có 0 lượt nháp.

## Kiểm chứng

- Với code, chạy `python -m pytest -q -k <tên kiểm trong bảng>` trong backend sau khi viết test. Chứng minh lỗi trước sửa trên SHA thực tế và chạy lại cùng test. Nếu chỉ nghiệm thu, lưu kết quả đo thực tế. Với tài liệu thuần, RED/GREEN không áp dụng.
- Mỗi PR chạy `pnpm typecheck && pnpm lint && pnpm test && pnpm build && git diff --check` ở frontend và bộ kiểm liên quan. Với luồng kịch bản, kiểm browser 320 và 390 px. Đối chiếu numstat, review thread, GitHub checks và head SHA.
- Không nạp tệp môi trường của repo. Dùng SQLite tạm và dữ liệu hư cấu, giữ bản ghi thật và khóa ngoài Git. Ghi evidence đã ẩn thông tin, ảnh tĩnh và GIF theo bước ở hồ sơ QA.
- Chạy thử hạ tầng đo bằng fixture trước khi có Gemini. Kiểm lại bằng model thật tại #352 và #353. Mỗi ca lưu riêng snapshot trước/sau sửa, trace đọc lại, kết quả metric v1, thời lượng diễn thử và PDF. Thiếu bằng chứng phải ghi rõ.
- Kiểm tra lại các thông số tương thích khi triển khai #338 và #346. Không mở dịch vụ trả phí nếu chưa có ngân sách được phê duyệt.

## PR 1 · #337

Chuẩn hóa lựa chọn cấu hình tại backend và Compose, giữ mặc định local. Staging cho phép tắt AI, giữ Google Login.
Benchmark yêu cầu phiên bản metric, bộ dữ liệu, model, provider và SHA rõ ràng. Kiểm các lỗi bằng giá trị hư cấu.

Kết quả trước khi mở PR trên checkout cách ly, dùng SQLite tạm và tắt tự nạp dotenv.

- `python -m pytest -q tests/test_runtime_profiles.py` lỗi 11/13 trên dev vì tự tìm dotenv, fallback provider và thiếu kiểm phiên bản. Sau sửa đạt 13/13.
- Backend đạt 1.078, bỏ qua 1. Frontend, browser mobile 48/48 và Compose smoke HTTPS đạt. Cập nhật tài liệu kế hoạch có RED/GREEN N/A. Kiểm liên kết, nhánh và phụ thuộc với GitHub.
- Tổng thực tế 467 dòng. Cập nhật SHA head và kết quả CI trong nhật ký QA sau khi push.

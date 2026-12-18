# Chuyển giữa Gemini Developer API và Vertex AI

[Issue #601](https://github.com/thomasMinh1995/firstframe-ai/issues/601) · 18/12/2026 · Feature · [Hướng dẫn vận hành](../../../deploy/staging/README.md) · [Mẫu môi trường](../../../backend/.env.example).
Mốc đối chiếu [dev 4db8fed](https://github.com/thomasMinh1995/firstframe-ai/commit/4db8fedb998b4f575a1c907292b232287bad2fe4) trùng `origin/dev` tại thời điểm lập kế hoạch.

## Mục tiêu và giới hạn

Người vận hành đổi nơi gọi Gemini bằng cấu hình backend. Giữ nguyên API của FirstFrame, giao diện, prompt, đăng nhập Firebase và dữ liệu đang lưu. Không nâng cấp billing, đổi liên kết thanh toán, bật dịch vụ, cấp IAM, tạo khóa tài khoản dịch vụ hay chuyển staging thật trong phạm vi #601. Nếu thiếu điều kiện, dừng ở bước kiểm tra và giữ cấu hình đang hoạt động.

## Cấu hình mục tiêu

Giữ `AI_PROVIDER=gemini` ở backend, `STAGING_AI_PROVIDER=gemini` khi triển khai và `GEMINI_MODEL` ở cả hai chế độ. Staging mặc định vẫn tắt AI. Không thay đổi quy tắc chọn provider của local auto hay benchmark.

| GEMINI_BACKEND | Cấu hình cần có | Đích và xác thực |
|---|---|---|
| Không đặt hoặc `developer` | `GEMINI_API_KEY` | Giữ REST v1beta của generativelanguage.googleapis.com và x-goog-api-key |
| `vertex` | `VERTEX_PROJECT_ID`, `VERTEX_LOCATION=global`, ADC | REST v1 của aiplatform.googleapis.com với OAuth Bearer |
| Giá trị khác hoặc rỗng tường minh | Báo lỗi cấu hình trước khi gọi | Không thử backend khác |

Ví dụ cho backend local sau khi triển khai, với dự án và model đã được phép dùng.

```dotenv
AI_PROVIDER=gemini
GEMINI_BACKEND=vertex
GEMINI_MODEL=gemini-3.5-flash-lite
VERTEX_PROJECT_ID=<project-id>
VERTEX_LOCATION=global
```

Dùng biến riêng để tránh lấy nhầm dự án Firebase hoặc dự án chứa VM. Phiên bản đầu chỉ nhận global. Kiểm tra định dạng project ID và model, không cho nhập hostname tùy ý. Trên staging, truyền biến chọn backend đã chuẩn hóa qua workflow → runtime → install → Compose. Khi biến GitHub chưa tồn tại, workflow truyền `developer` cho Gemini. Không đưa khóa Developer vào bước triển khai Vertex. Trong GitHub Environment `staging`, dùng secret `VERTEX_PROJECT_ID` để che giá trị trong log và variable `VERTEX_LOCATION=global`. Backend đọc cả hai qua môi trường.

## Điều kiện nghiệm thu

- [x] Dùng [endpoint global](https://docs.cloud.google.com/vertex-ai/generative-ai/docs/learn/locations) `https://aiplatform.googleapis.com/v1/projects/{project}/locations/global/publishers/google/models/{model}:generateContent`. Không gửi khóa Gemini cho Vertex hoặc Bearer cho Developer.
- [x] Lấy [ADC](https://docs.cloud.google.com/docs/authentication/application-default-credentials) khi cần gọi. Local dùng ADC người phát triển. GCE dùng danh tính runtime của VM, tách khỏi danh tính triển khai GitHub. Không lưu token vào tệp release.
- [x] Giữ `ProviderMetadata.provider=gemini` vì schema và review dùng giá trị này. Chỉ thêm `gemini_backend=vertex` vào parameters cho Vertex. Thiếu dấu này ở dữ liệu Gemini cũ nghĩa là Developer. Đổi backend giữa lượt phải chặn tiếp tục lẫn backend và hướng dẫn tạo lượt mới. Không sửa bản cũ.
- [x] Giữ `GEMINI_TIMEOUT_SECONDS`, `GEMINI_MAX_CALLS`, `GEMINI_RUN_OUTPUT_TOKENS`, phân bổ token mỗi lần gọi, chính sách retry và hạn chót, kể cả thời gian làm mới token. Không tự chuyển dịch vụ khi lỗi. Kiểm phản hồi JSON sai, bị chặn, thiếu usage, vượt giới hạn và ngắt giữa lượt.
- [x] `/api/ai/status` có xác thực cho biết backend khi cấu hình Gemini. Không gọi suy luận để kiểm tra. Không lộ project, nội dung phản hồi lỗi thô hoặc thông tin xác thực vào trace, log, lỗi trả về hay frontend.
- [x] Kiểm chuyển đổi và khôi phục bằng fixture, không dùng khóa thật hoặc gọi API ngoài trong CI.

## Thứ tự thực hiện

Ba PR theo thứ tự dưới đây, mỗi PR vào `dev` sau khi PR trước đã merge. Ghi lại SHA mới trước khi bắt đầu từng phần. Mỗi PR tối đa 499 dòng thêm và xóa cộng lại, kể cả test và tài liệu. Nếu vượt, tách phần độc lập và bổ sung mẫu PR trước khi mở. Hai PR đầu tham chiếu #601, PR cuối đóng issue.

### PR 1 · Gọi Vertex bằng ADC

`feat/gemini-vertex-transport` → `dev` · #601 · dự toán 405 dòng · [Mẫu PR](pr-1-body.md)

Tách hàm gửi HTTP trong `gemini_provider.py`. Thêm đường gọi Vertex nội bộ, chưa chọn qua factory. Khai báo trực tiếp `google-auth` và dependency HTTP cần thiết trong `backend/requirements.txt`. Dùng chung xử lý JSON, lỗi và ngân sách của Gemini.

Chạy từ `backend/` với các test mới trước và sau khi sửa.

```sh
python -m pytest -q tests/test_vertex_transport.py tests/test_gemini_provider.py
```

- Đỏ dự kiến. Test mới với HTTP và ADC giả không tìm được đường gọi Vertex. Xác nhận lỗi do thiếu hành vi, không do môi trường.
- Xanh khi đạt các kiểm tra sau. Xác nhận URL, payload có schema, header tách biệt, token hết hạn được làm mới, lỗi ADC không gửi request. Chặn redirect, kiểm deadline, lỗi 401/403/429/503 và timeout. So sánh cùng phản hồi mẫu qua hai đường gọi và kiểm log không có bí mật.

### PR 2 · Chọn dịch vụ khi tạo GeminiProvider

`feat/gemini-backend-selection` → `dev` · #601 · dự toán 360 dòng · [Mẫu PR](pr-2-body.md)

Đọc cấu hình trong `GeminiProvider.from_env()`. Giữ factory và tên provider. Đưa dấu nhận diện Vertex vào metadata và trạng thái staging. Kiểm cả `workflow.py`, `draft_workflow.py` và trace khi tiếp tục bản nháp.

Chạy từ `backend/` với các test mới trước và sau khi sửa.

```sh
python -m pytest -q tests/test_gemini_backend.py tests/test_provider_factory.py tests/test_runtime_profiles.py tests/test_staging_gemini.py tests/test_provider_checkpoint_recovery.py tests/test_gemini_scene_review.py
```

- Chạy thêm `python -m pytest -q tests/test_gemini_probe.py` để xác nhận công cụ thử riêng của Developer dừng khi shell chọn backend khác.
- Đỏ dự kiến. Khi chỉ có cấu hình Vertex, bản cũ đòi API key. Khi có cả khóa, bản cũ bỏ qua lựa chọn backend.
- Xanh khi đạt các kiểm tra sau. Kiểm hai hướng đổi backend cùng model, bản nháp cũ, cấu hình sai, disabled, auto và provider khác. Kiểm giới hạn theo lượt, schema screenplay, review, dữ liệu trace đã lọc. Trạng thái không gọi ADC hay model, chỉ phản ánh cấu hình.

### PR 3 · Đóng gói staging và hướng dẫn chuyển đổi

`feat/staging-gemini-backend` → `dev` · #601 · dự toán 420 dòng · [Mẫu PR](pr-3-body.md)

Cập nhật `.github/workflows/staging.yml`, `compose.staging.yaml`, `deploy/staging/{runtime.sh,install.sh,smoke.sh,README.md}` và ví dụ biến môi trường. Thay điều kiện dựa vào sự có mặt của khóa trong cài đặt và kiểm tra release bằng lựa chọn backend tường minh.

Chạy từ gốc repo với các test mới trước và sau khi sửa.

```sh
python3 -m unittest discover -s deploy/staging/tests && bash deploy/staging/smoke.sh
```

- Đỏ dự kiến. Thêm test vào `test_deploy.py` và `test_actions.py`. Script cũ từ chối Vertex không có khóa hoặc bỏ qua chế độ đã chọn.
- Xanh khi đạt các kiểm tra sau. Dùng giá trị giả thử Developer → Vertex → Developer → disabled. Chỉ Developer nhận secret, chỉ Vertex nhận dự án và vị trí. Kiểm cấu hình backend, trạng thái, quyền tệp 600 và rollback. Frontend, proxy, log và archive không nhận bí mật. Không kết nối GCP.

## Kiểm tra chung và khôi phục

Dùng checkout cách ly, SQLite tạm, dữ liệu hư cấu, tắt dotenv và ghi dataset. Giả lập cả thông tin xác thực lẫn HTTP. Trước mỗi PR chạy toàn bộ `python -m pytest -q` trong backend, kiểm tra staging ở PR 3 và `pnpm typecheck && pnpm lint && pnpm test && pnpm build && git diff --check` trong frontend. Kiểm `git diff --check origin/dev...HEAD` và `git diff --numstat origin/dev...HEAD` ở gốc.

1. Riêng trước khi bật Vertex thật, cần xác nhận truy cập metadata từ container, scope cloud-platform và [quyền dự đoán](https://docs.cloud.google.com/vertex-ai/generative-ai/docs/access-control) `aiplatform.endpoints.predict` của danh tính VM trên dự án đích. Trước khi đổi, ghi lại backend, model và các giới hạn cũ. Kiểm tra dự án có sẵn, quyền, vị trí xử lý và model được hỗ trợ. Không giả định ưu đãi tín dụng vẫn còn hiệu lực.
2. Áp dụng cấu hình mới bằng cách tạo lại backend hoặc triển khai lại staging. Đọc trạng thái cấu hình và kiểm chức năng lưu dự án. Một lần gọi thật để xác nhận quyền là bước vận hành riêng ngoài #601.
3. Khi cần quay lại, đặt `GEMINI_BACKEND=developer`, khôi phục model cũ và tham chiếu secret Gemini, tạo lại backend rồi kiểm tra trạng thái. Nếu cần dừng AI, đặt `STAGING_AI_PROVIDER=disabled` và triển khai lại. Kiểm cả cấu hình khi quay về release cũ.

## Kết quả kiểm chứng

- PR 1 từ `4db8fed`, phần mã `f5b1ccc`. Trước sửa 22 ca thiếu đường gọi Vertex và 34 ca đạt. Sau sửa và bổ sung ca metadata VM đạt 57/57. Mô phỏng thêm OAuth cá nhân và ADC trên VM với mọi kết nối mạng bị chặn.
- Kiểm tra chỉ đọc ngày 18/12/2026 cho thấy VM có scope cloud-platform và dự án thử đã bật API. Chưa thấy quyền gán trực tiếp cho danh tính VM ở cấp dự án đích. Cần kiểm tra quyền hiệu lực, kể cả kế thừa, trước khi bật Vertex. Không thay đổi IAM hay billing.
- Toàn bộ backend 4.204 ca đạt, 1 bỏ qua và 7 cảnh báo. Frontend đạt đủ chuỗi kiểm với 44 bộ test. Chi tiết trong [PR 1](pr-1-body.md).
- [PR #604](https://github.com/thomasMinh1995/firstframe-ai/pull/604) cập nhật nền lên `3512920` sau #603. Head `823825fae927fe71a8a6febdc35f947959198aef` qua 4/4 kiểm tra, tự review và squash vào `dev` ở `25351c201dcb3a48dd340cb59c5253d8309040b5`. [Staging](https://github.com/thomasMinh1995/firstframe-ai/actions/runs/50308012730) xác nhận đúng SHA, AI vẫn tắt và HTTPS trả 200/200/401.
- PR 2 từ `25351c2`, mã kiểm `dc3333e`. Đối chiếu cùng 159 ca trên nền cũ có 21 lỗi và 138 ca đạt, sau sửa đạt 159/159. Cả hai chiều đổi backend đều chặn tiếp tục và giữ nguyên bản nháp, quay lại đúng lựa chọn cũ cho phép tiếp tục.
- Công cụ quota Developer trước sửa gửi đến HTTP giả ở cả 3 trường hợp chọn sai backend. Sau sửa đạt 9/9 ca kiểm công cụ, 12/12 khi kết hợp với ca hợp đồng có cấu hình shell trái dự kiến. Kiểm tra tích hợp bổ sung đạt 172/172.
- Sau khi #606 vào `dev` ở `2edbce8`, cập nhật nhánh lên `72bf76f`. Chạy bộ kiểm PR 2 kèm `tests/test_gemini_probe.py` trên nền mới. Trước sửa có 24 lỗi và 144 ca đạt, sau sửa đạt 168/168. Kiểm liên quan #606 và Gemini đạt 154/154.
- Kiểm ngoại tuyến qua factory với Google Auth thật, HTTP và metadata giả cho local, staging và benchmark. Cả ba không lấy token khi khởi tạo, hai yêu cầu mô phỏng dùng chung một token hợp lệ.
- Kiểm chung PR 2 sau #606 đạt 4.254 ca backend, 1 bỏ qua và 7 cảnh báo, frontend đủ 44 bộ, typecheck, lint, build và kiểm tra diff. Chi tiết trong [PR 2](pr-2-body.md).
- [PR #607](https://github.com/thomasMinh1995/firstframe-ai/pull/607) đã tự review, đạt 4/4 kiểm tra trên `14b887f76a510da85dad39c4ee0154ba278d2921`, squash vào `dev` tại `acb2edb41262a7ad13182cc66a993871d11e4b60`. Kiểm tra song ngữ ban đầu timeout ở bước chọn dàn cảnh, chạy lại job trình duyệt trên cùng SHA đã đạt. Không đổi giao diện hoặc test trình duyệt. [Staging](https://github.com/thomasMinh1995/firstframe-ai/actions/runs/50312330091) xác nhận bản `acb2edb`, kết quả HTTPS 200/200/401 và `STAGING_AI_PROVIDER=disabled`.
- PR 3 từ `acb2edb`, mã kiểm `e256933`. Trên nền cũ, 78 test staging báo 16 lỗi kể cả ca con vì chưa chọn được Vertex không khóa, nhận cấu hình sai và không cách ly môi trường release. Sau sửa có 77 test đạt, 1 test dành riêng cho GitHub-hosted runner được bỏ qua ở local.
- Docker lần đầu từ chối ID dự án giả chứa ký tự không hợp lệ. Sau khi sửa fixture, cả chuỗi Developer → Vertex → Developer → disabled đạt, dự án SQLite vẫn mở được. Kiểm ngoại tuyến riêng trên image với 5 cấu hình qua installer và Compose, cả 5 nhận đúng backend và đều từ chối khi yêu cầu backend khác.
- Cập nhật theo [#608](https://github.com/thomasMinh1995/firstframe-ai/pull/608) ở `31cb414`, kiểm lại trên `1632c4d` vì có thay đổi chính sách tiếp tục bản nháp. Đạt cả 327 ca kết hợp về chọn dịch vụ, giới hạn, bản nháp và ngôn ngữ. Kiểm lại staging, Docker và các bộ kiểm tra chung sau khi cập nhật.
- Backend đạt 4.265 ca, 1 bỏ qua và 7 cảnh báo có sẵn. Frontend đạt 44 bộ test và toàn bộ kiểm tra chung. Không thay đổi billing, IAM, secret thật hay bật Vertex trên staging. Chi tiết trong [PR 3](pr-3-body.md).

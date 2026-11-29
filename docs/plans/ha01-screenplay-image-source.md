# HA-01 — Nguồn ảnh từ kịch bản đã lưu

Ngày lập/review: 29/11/2026. Source đối chiếu: `origin/dev`
`cf8da7d634a97464300bd2a78eb655cb5b7fff53`, đã gồm BK-07.
Hợp đồng nguồn ảnh đã được chuẩn bị trên nhánh HA-01, cùng ba test
trong bộ nhớ. PR 10 chờ nền auth/phân quyền và kiểm thử tích hợp trên
Postgres local theo yêu cầu mới của chủ sản phẩm.

## Kết quả kiểm tra nền

| Source trên dev | Kết quả |
| --- | --- |
| `backend/app/main.py` | Không có middleware/dependency xác thực hoặc router auth |
| `backend/app/application/project_store.py` | Bảng projects gồm id/revision/data; không có owner hoặc truy vấn theo user |
| `backend/app/api/routes/projects.py` | Load/list dự án theo ID/store, không kiểm chủ sở hữu |
| `backend/app/api/routes/scene_sketches.py` | Tạo/stream/giữ/bỏ/đọc ảnh dựa trên load_project; kiểm ảnh thuộc dự án không đồng nghĩa người gọi được quyền vào dự án |
| `frontend/app/SceneSketchPanel.tsx`, `projectsApi.ts`, `screenplayExport.ts` | Ảnh dùng URL trực tiếp qua Image; fetch dự án/PDF chưa có transport auth. Image không tự gắn Bearer header |

Kiểm chứng bằng TestClient, SQLite trong TemporaryDirectory, tắt dotenv,
không gọi model: POST dự án không token trả **201**; GET danh sách/dự án
trả **200**; GET dự án với Bearer token giả vẫn **200**. Chưa chạy kiểm
hai tài khoản vì dev chưa có khái niệm tài khoản. Không coi CORS, UUID,
`no-store` hoặc kiểm project_id/asset_id là phân quyền.

Kiểm tra lại từ GitHub ngày 29/11/2026: `origin/dev` vẫn ở `cf8da7d`.
TestClient cho cùng kết quả `201 / 200 / 200 / 200`. Hai test hiện có về
đọc ảnh M2 và xuất PDF từ snapshot đã chọn đều đạt với dữ liệu thử và
request không có token. Chốt chặn auth/phân quyền của PR 10 vẫn còn.

Workspace chính có mã Firebase/Google Login riêng nhưng không có trong
snapshot dev đã kiểm. Metadata Git workspace chính báo pack lỗi khi đọc;
không sửa, reset hoặc copy nguyên thay đổi local vào plan/nhánh này.
Không đọc env, token hoặc DB thật; không xác minh đăng nhập Google thật.

## Chốt phụ thuộc auth trước PR 10

Làm/review phần auth bằng PR riêng từ dev sạch, tận dụng mã Google/Firebase
đã có ở workspace nếu phù hợp; không chọn thêm nhà cung cấp, RBAC hoặc
hệ thống tài khoản mới trong HA-01. Không lấy giao diện đăng nhập làm
bằng chứng backend đã bảo vệ dữ liệu.

Gate tối thiểu phải được kiểm trên commit đã merge:

- Thiếu/hết hạn/token giả bị từ chối trước khi đọc dự án, mở stream hoặc
  gọi provider. Chính sách local nếu có phải tường minh, không âm thầm
  fallback khi Google/token lỗi. Health/preflight theo chính sách auth.
- Danh sách chỉ có dự án của người gọi; user B không đọc/sửa dự án A,
  bản lịch sử, nguồn PDF hoặc ảnh A dù biết đủ ID. Tạo/giữ/bỏ/stream ảnh
  cũng kiểm owner, không chỉ route GET. Không tin owner gửi từ client.
- Dự án SQLite cũ chưa có owner có chính sách rõ: không tự giao cho người
  đăng nhập đầu tiên. Chốt việc gán owner có kiểm soát hoặc giữ local;
  không đổi DB thật bằng test hay migration ngầm trong HA-01.
- Ảnh riêng và PDF tải được qua auth transport hiện có sau khi nền merge.
  Với Bearer auth, dùng fetch được xác thực → Blob URL nếu cần; thu hồi
  URL khi đổi ảnh/logout/unmount, không cho token vào query/path/storage
  ảnh. Không dựng signed URL, CDN hoặc endpoint ảnh public để né auth.
- Dùng verifier giả, hai user, Postgres local riêng và thư mục ảnh tạm
  để kiểm quyền qua router với middleware và kiểm owner đang bật.

Giữ phần chuẩn bị HA-01 trên nhánh local đến khi auth và kiểm thử
Postgres sẵn sàng trên dev. Sau đó cập nhật nhánh từ dev, kiểm lại quyền
và chạy các gate trên SHA mới trước khi mở PR.

## HA-01 thực sự cần làm

Ảnh M2 hiện lưu `SceneSketch.source_outline`, `scene_id` là ID cảnh dàn
cảnh. `screenplaySketches()` chỉ nối ảnh đã chọn với dàn cảnh đóng băng
trong kịch bản. Ảnh có thể vẫn khớp M2 sau khi tác giả sửa khối hành động
hoặc thoại M3; nó không phải ảnh sinh từ bản kịch bản vừa sửa.

PR 10 chỉ chuẩn bị hợp đồng nguồn cho HA-02, chưa tạo ảnh hoặc nút mới:

1. Một cấu trúc nguồn nhỏ gồm `source_revision`, `source_screenplay`
   (deep copy Screenplay đã lưu) và `target_scene_id` của ScriptScene.
   Dùng Screenplay/ScriptScene hiện có; không chép thêm source_outline
   bên cạnh vì snapshot đã chứa nó. Trước mắt chỉ nhận bản đang lưu,
   chưa thêm bộ chọn lịch sử, chọn khối hoặc chọn khung hình.
2. Một hàm capture/validate trong application nhận project đã được tải
   qua kiểm quyền, revision và scene ID. Revision sai → conflict; chưa có
   screenplay, ID không thuộc screenplay hoặc không có hành động đã viết
   → lỗi nguồn, không gọi provider. Chỉ cảnh đích cần có hành động; không
   bắt hoàn tất toàn phim hoặc chọn nguồn xuất PDF để được minh họa.
   Model nguồn kiểm cảnh đích cả lúc tạo và khi đọc lại snapshot đã lưu.
3. Context lấy từ chính snapshot kịch bản, gồm nguồn ý đồ và provenance
   đã đóng băng; không trộn brief/dàn cảnh mới hoặc buffer chưa lưu.
   Không biến đề xuất AI trong provenance thành lựa chọn đã chốt.
4. Đối chiếu cùng bản bằng `screenplay_content()` hiện có: giữ ID, thứ tự,
   heading, kind/speaker/text, nguồn và provenance; bỏ đúng counter
   version/source_revision đã được helper loại. Bản khác ID không khớp
   dù cùng chữ. Đổi M2 hiện tại không tự đổi snapshot M3 đã lưu.

Hợp đồng được HA-02 dùng khi checkpoint lượt ảnh, dưới owner gate và
optimistic locking hiện có. HA-01 **không tạo record rỗng trong project,
collection lựa chọn, endpoint “đóng băng nguồn” hoặc UI trung gian** chỉ
để chờ HA-02. Chưa thêm lifecycle/asset/provider metadata trước khi có
lượt ảnh. Đây là bước chuẩn bị source contract, chưa phải tính năng ảnh
cho người dùng; không tuyên bố HA-01 tự tạo hoặc hiển thị được ảnh M3.

Giữ nguyên ảnh M2, ID/map lựa chọn M2 và cách đọc ảnh cũ. HA-02 sẽ lưu
nguồn M3 riêng, không reinterpret bản ghi M2 hay ghi đè lựa chọn cũ.
Khi source không còn khớp, ảnh cũ vẫn thuộc snapshot cũ để đối chiếu;
không tự nhận vào bản hiện tại. Cách hiển thị/chọn/xuất thuộc HA-02/03.

## Chỗ sửa và kiểm chứng sau auth

- `backend/app/api/schemas/projects.py`: kiểu nguồn nhỏ dùng Screenplay
  hiện có; không đổi shape SceneSketch M2 hoặc schema SQLite.
- `backend/app/application/screenplay_image_source.py`: chỉ capture và
  đối chiếu nguồn nói trên, không registry/source engine hoặc router mới.
- `backend/tests/test_screenplay_image_source.py`: test hành vi bằng
  snapshot tổng hợp. Không thêm frontend/runtime hook chưa có người gọi;
  HA-02 nối helper này vào route tạo ảnh thực, không thêm bước API.

Test mới trước/sau cùng assertions: sửa bản live không làm đổi snapshot;
ID cảnh M3 khác ID dàn cảnh; counter-only còn khớp; đổi khối/thoại/speaker,
thứ tự, ý đồ/provenance hoặc script ID thì không khớp. ID lạ/revision cũ,
chưa có hành động không tạo nguồn; cảnh khác chưa hoàn tất không chặn.
Test ảnh M2 cũ vẫn giữ nhãn/nguồn và không thành ảnh của M3 sau khi sửa.

Test nguồn mới dùng mô hình dữ liệu trong bộ nhớ. Các test cần DB,
gồm hồi quy scene_sketches, screenplay selection/context và full backend,
chạy trên Postgres local riêng sau khi có lớp lưu trữ tương thích. Tắt
đọc dotenv và truyền cấu hình DB local tường minh. Tại `cf8da7d`, store
và fixture vẫn gọi SQLite trực tiếp, vì vậy nhóm test tích hợp này còn chờ. Giữ typecheck/lint/test/build frontend, diff check và
CI trên đúng SHA theo kế hoạch beta. Không mock để kết luận quyền đã đạt;
auth gate dùng test tích hợp riêng. Không gọi Qwen/MFLUX hoặc tải model
để chứng minh một snapshot được giữ đúng. Docs-only: RED/GREEN N/A.

Nhánh triển khai giữ `fix/screenplay-image-source`, base dev
sau auth, squash; dự toán tối đa 450 dòng, trần <500 tính cả test/docs.
Nếu cần thêm runtime/API/collection mới, đưa đúng sang HA-02 thay vì mở
rộng PR 10. Không làm HA-02/03, auth, quota, backup hoặc Postgres trong
cùng PR. Không mở/merge PR triển khai ở lượt lập plan này.

## Review tính gọn và định hướng FirstFrame

- Auth là chốt chặn có bằng chứng, không phải việc nhỏ nhét vào PR ảnh.
- Một source contract + helper + test; không tạo workflow chọn nguồn lần
  hai, endpoint dự phòng hoặc persistence chưa dùng. Không cần AI ở HA-01.
- Ảnh minh họa phải theo chữ tác giả đã lưu, không quyết định hành động,
  nhịp, kết thúc hoặc sửa kịch bản. Thiếu ảnh không chặn viết/lưu/PDF chữ.
- Chưa hỗ trợ sinh ảnh lịch sử/chọn block/giữ mặt hoặc trang phục xuyên
  phim; chỉ xét sau nếu nhu cầu thực tế và HA-02 chứng minh cần.
- Pilot bỏ qua theo yêu cầu; kiểm quyền, bảo toàn dữ liệu và gate kỹ thuật
  vẫn giữ. #96 chưa đạt chất lượng critic không được ghi thành đã giải quyết.

Phần nguồn ảnh đã qua test trong bộ nhớ. Các gate còn lại trước khi mở
PR 10 là auth/phân quyền trên dev và test tích hợp trên Postgres local.

RED tại `cf8da7d` với `pytest -q tests/test_screenplay_image_source.py -x`
dừng ở ca capture vì module HA-01 chưa tồn tại. Cùng bộ test sau sửa đạt
3/3. Typecheck, lint, 29 suite frontend, build và diff check đều đạt
trong worktree sạch, không nạp `.env`. Chưa chạy hồi quy cần DB.

Review nhánh `fix/screenplay-image-source` bổ sung ca đọc lại snapshot có
ID dàn cảnh hoặc cảnh chưa có hành động. Ca này đỏ tại `8ef3775` vì model
chấp nhận ID dàn cảnh. Sau khi chuyển điều kiện kiểm cảnh vào model,
4/4 test HA-01 đạt. Kiểm tra lại `origin/dev` tại `cf8da7d` bằng TestClient
và store giả trong bộ nhớ cho thấy yêu cầu không token hoặc token giả vẫn
đọc được dự án tổng hợp. Store trên dev dùng SQLite và chưa có tích hợp
Postgres. Docker Desktop tạm dừng khi kiểm tra. PR 10 vẫn chờ cả hai gate.

Review tiếp tại `e9963c0` tái hiện trường hợp cảnh đích mất liên kết với
cảnh gốc trong dàn cảnh của snapshot. Model nay kiểm liên kết lúc capture
và lúc đọc lại. Ca hồi quy mới đỏ trước sửa rồi xanh cùng bộ 5 test HA-01.

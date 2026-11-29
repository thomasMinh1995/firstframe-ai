# QA-02 kỹ thuật — Diễn tập beta trên SQLite

PR 16 lấy nền `origin/dev` tại `a0efaa47d59f52b7273b7e3f6b65a69908c9cdeb`
sau PR #149. Auth #131/#133/#135, phục hồi SQLite #110 và PDF kèm ảnh #147
đã tích hợp. PR 16 kiểm bốn phần trên cùng nền và ghi bằng chứng theo
từng phần. Khi triển khai, fetch lại dev trước khi tạo nhánh
`codex/ff-sb-16-beta-rehearsal`.

## Môi trường thử

Dùng checkout sạch, SQLite, dataset và ảnh riêng trong thư mục tạm
ngoài vùng đồng bộ. Đặt `PYTHON_DOTENV_DISABLED=1` trước khi import
backend, kiểm checkout không có `.env` ở root, backend và frontend.
Chạy localhost với cấu hình truyền tường minh, ghi SHA và phiên bản tool.
Dùng provider giả đếm call cho diễn tập kỹ thuật. Một lượt MFLUX thật
chỉ chạy sau bước kiểm runtime bên dưới.

## 1. Auth và cách ly dự án

- Tái dùng `test_authentication.py`, `authentication.cjs` và browser
  `authentication.browser.cjs` với build Google và Firebase fixture
  như CI. Hai chủ giả A/B và một admin đủ kiểm list riêng, quyền owner
  và quyền datasets/demo. Kiểm 401 khi thiếu hoặc hết hạn token, 403
  với route admin, và 404 ở route dự án của A khi B/admin truy cập.
- Dùng cùng project A có PNG M3 và bản chọn sẽ đem backup. Trước khi
  backup, xác nhận A đọc được PNG và PDF kèm ảnh, B/admin bị chặn với
  đúng project ID và asset/selection ID đã biết. Thử route stream với
  tài khoản B và kiểm số call, revision giữ nguyên. Browser kiểm đăng
  nhập lại cùng tài khoản, đổi tài khoản, logout và thu hồi Blob URL
  ảnh cũ. Tái dùng test loopback/CORS và quyền dự án legacy hiện có.
- Báo cáo ba kết quả riêng: middleware với verifier giả, browser với
  SDK/API giả, Google thật. Nếu có Firebase staging và tài khoản thử
  đã cấp, smoke đăng nhập, gọi `/api/auth/me` và mở dự án trên đúng
  origin. Nếu thiếu, ghi **Chưa kiểm** cho Google thật.

## 2. Quota và lượt gọi trùng

- Trên dev, giới hạn là theo dự án: 20 lượt phác cho mỗi nhóm M2/M3,
  100 lượt viết thử, góp ý, chọn nguồn và tạo nháp theo từng bộ đếm.
  Lượt lỗi hoặc đã bỏ còn trong lịch sử ảnh vẫn tính vào trần. Có chặn
  lượt tạo nháp hoặc ảnh đang chờ. Ghi quota và ngân sách QA riêng.
- Dùng fixture hợp lệ ở sát ngưỡng, thay vì gọi model hàng chục lần.
  Ca chính là M3 từ 19 → 20 qua `/screenplay-sketches/stream`. Lượt 20
  trả sự kiện cuối `result` và gọi provider giả đúng một lần. Gửi lại
  nguyên payload, gồm request ID và revision lúc gửi, phải nhận kết quả
  cũ. Dùng request ID mới và revision hiện hành cho lượt 21. Stream có
  HTTP 200 và sự kiện cuối `error` báo chạm trần. Kiểm số lượt và số
  call giữ nguyên, project B vẫn tạo được lượt hợp lệ. Tái dùng test
  trần 100 lựa chọn và guard lượt tạo nháp; route JSON kiểm theo mã
  trạng thái của route.
- Tái dùng ca mất phản hồi trong `screenplay-image-panel.browser.cjs`
  và test xung đột revision. Xác nhận kiểm tra lại lượt đang chờ hoặc
  gặp xung đột không tạo call trùng. Viết tay, lưu, đọc và tải PDF
  đã chọn vẫn dùng được ở trần. Ngân sách theo UID hoặc theo ngày, nếu
  cần cho beta, ghi thành yêu cầu vận hành riêng.

## 3. Backup và restore SQLite

- Tái dùng [runbook SQLite](https://github.com/thomasMinh1995/firstframe-ai/blob/a0efaa47d59f52b7273b7e3f6b65a69908c9cdeb/docs/testing/sqlite-recovery-2026-11-23.md)
  và `test_sqlite_recovery.py`. Trước backup, chờ lưu chữ và dừng writer,
  autosave và worker trên dữ liệu thử. Dùng SQLite backup API cho
  `projects.sqlite3` (gồm `projects` và `draft_runs`) và sao chép cả
  `scene-images/`. Kiểm `PRAGMA integrity_check`, lưu SHA và checksum.
  Nút tải JSON là bản sao chữ/metadata; bài restore dùng SQLite và cây ảnh.
- Dự án A có chữ Việt, lịch sử, PNG M3 đã giữ và bản chọn với ID ảnh
  đóng băng. Trước backup, kiểm PDF kèm ảnh thực sự nhúng PNG đó và lưu
  checksum. Sau backup, thay đổi nguồn thử rồi tách nó khỏi backend QA.
  Khôi phục vào thư mục mới, kiểm integrity/checksum của bản phục hồi
  trước khi khởi động backend. So quyền A/B và `owner_uid`, revision,
  lịch sử, ID đã giữ, checksum PNG và PDF với bản trước backup. Xác
  nhận PNG vẫn được nhúng sau restore và thử lưu thêm một lần từ A.
- Tái dùng checkpoint lượt tạo nháp của process cũ trong fixture.
  Sau restore, lượt đó chuyển `interrupted`, giữ candidate và call
  đã ghi, số lần gọi provider không tăng. Giữ nguồn gốc đến khi bản
  phục hồi qua kiểm.

## 4. Blocker MFLUX

[QA-01](https://github.com/thomasMinh1995/firstframe-ai/blob/a0efaa47d59f52b7273b7e3f6b65a69908c9cdeb/docs/evaluations/qa01-independent-quality-2026-11-29/README.md)
ghi timeout lúc Python khởi động. Khi lập plan, `pyvenv.cfg`,
`text_encoder/1.safetensors` và hai shard transformer tại model đã pin
vẫn mang cờ macOS `dataless`.

1. Ghi host mục tiêu và khả năng chạy Apple Silicon/MLX của adapter
   hiện có. Ở thư mục QA ngoài vùng đồng bộ, kiểm đường dẫn thật sau
   symlink, cờ `dataless` và đọc có giới hạn thời gian với runtime,
   `pyvenv.cfg`, tokenizer/config và các shard theo index đã pin.
   Dùng bản local đầy đủ nếu có. Nếu host hoặc các file chưa sẵn
   sàng, ghi **Bị chặn** cùng tên thành phần và số call ảnh bằng 0.
2. Khi kiểm file qua, chạy `backend/scripts/check_scene_image_runtime.py`
   ở checkout QA với cùng runtime/cache sẽ thử ảnh. Script có timeout
   30 giây và xác nhận parser/argv. Ghi sức khỏe file, kết quả parser
   và kết quả sinh PNG ở ba mục riêng.
3. Sau khi parser qua, bật `SCENE_IMAGE_PROVIDER=mflux` chỉ cho
   backend QA. Thử một cảnh hư cấu đã lưu qua
   `/screenplay-sketches/stream`, timeout 180 giây. Chỉ ghi sinh ảnh
   **Đạt** khi sự kiện cuối `result` có lượt `ready`, đọc được PNG
   768×432, nguồn đúng scene/revision và giữ được ảnh. Nếu thất bại,
   giữ sự kiện lỗi, log, số call và thời gian. Fixture vẫn kiểm được
   đường viết và PDF chữ.

## Bàn giao PR 16

- Báo cáo ma trận **Đạt / Chưa đạt / Bị chặn / Chưa kiểm** cho auth,
  quota, restore và MFLUX. Ghi lệnh, phạm vi fixture, SHA và kết quả
  quan sát. Lưu log/checksum ngoài diff, lược token và dữ liệu nhạy cảm.
  Báo cáo vẫn ghi blocker khi merge; nghiệm thu kỹ thuật đánh dấu từng
  phần theo bằng chứng.
- Chạy full backend, Chromium liên quan, và `pnpm typecheck && pnpm lint
  && pnpm test && pnpm build && git diff --check`. PR báo cáo ghi
  RED/GREEN N/A. Lỗi tái hiện cần sửa đi PR riêng có RED/GREEN.
- Ưu tiên một PR báo cáo dưới 300 dòng theo dự toán, trần **499 dòng
  thêm và xóa** tính cả code, test và tài liệu. Điền
  [mẫu PR 16](screenplay-core-beta/pr-16-body.md), base `dev` và squash
  merge sau khi CI đúng SHA xanh. Pilot người dùng giữ trạng thái bỏ qua.

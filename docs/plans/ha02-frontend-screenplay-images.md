# HA-02 frontend — Phác ảnh từ cảnh kịch bản đã lưu

Baseline `origin/dev` tại `ccfa96d4efd90d31cbf0b818d67b45faab02b839` đã có
[HA-02 backend](ha02-backend-screenplay-images.md). Tác giả tạo một ảnh phác
từ cảnh đang viết, xem ảnh cùng nguồn đã lưu rồi chủ động giữ hoặc bỏ.
Đặt mục **Phác hình từ kịch bản** dạng thu gọn cạnh cảnh đang viết trong
`ScreenplayEditor`, bên ngoài panel góp ý. Đọc và xuất PDF có ảnh thuộc HA-03.

## Hợp đồng dùng từ backend

| Việc | API và dữ liệu |
| --- | --- |
| Tạo | `POST /api/projects/{project_id}/screenplay-sketches/stream` với `revision`, `request_id`, `scene_id` của M3 và `instructions` tùy chọn. |
| Đọc lại | `GET /api/projects/{project_id}` trả `screenplay_sketches`, `selected_screenplay_sketches`, `applicable_screenplay_sketch_ids`. |
| Xem PNG | `GET /api/projects/{project_id}/screenplay-sketches/{id}/image` với phiên hiện có. |
| Giữ hoặc bỏ | `POST /api/projects/{project_id}/screenplay-sketches/{id}/keep` hoặc `/discard` với revision đã xác nhận. |

Lọc theo `source.target_scene_id` của cảnh kịch bản, ghép cùng ID dự án và
kịch bản đang mở. Dùng `applicable_screenplay_sketch_ids` của server để biết
ảnh có thể giữ. So nguồn theo toàn bản kịch bản là quy tắc HA-01. Dữ liệu ảnh
M3 là metadata đọc từ server. `editableProject()` vẫn gửi nội dung được phép sửa.

## PR 12A — Xem, giữ và bỏ lượt đã lưu

Nhánh `feat/ff-sb-12-scene-image-panel` từ `origin/dev`, phụ thuộc PR 11.
Dự toán 350–450 dòng thêm và xóa, gồm test và tài liệu.

1. Thêm kiểu ảnh M3 và ba trường tùy chọn vào `Project`. Dùng lại guard
   UUID, trạng thái và `isScreenplay` trong `isProject`. Kiểm snapshot có
   cảnh đích, revision số nguyên, tối đa 20 lượt và map lựa chọn hợp lệ.
   Response cũ thiếu các trường M3 vẫn đọc được. Cho `sameEditableContent`
   nhận biết quyết định giữ/bỏ M3 để `inspect` giữ đúng hàng rào khi tab
   khác vừa đổi lựa chọn.
2. Dùng lại `SketchImage` với đường PNG M3. Chế độ Google dùng
   `authenticatedFetch` và Blob URL. Giữ kiểm `image/png`, hủy tải và thu
   hồi URL khi đổi ảnh, cảnh hoặc phiên. Mục phác hình mở được khi cảnh có
   lượt đã lưu. Hiện ảnh `ready`, bản kịch bản nguồn và trạng thái đang
   chờ, lỗi, đã bỏ hoặc nguồn cũ. Ảnh nguồn cũ còn xem để đối chiếu. Ảnh
   thiếu tệp có thông báo tại chỗ, tác giả vẫn viết và lưu được.
3. Nối `keep` và `discard` qua `projectRequest` và `Workspace.run()` cho
   thao tác ngắn. Giữ ảnh chỉ khi bản tác giả sạch, ảnh `ready` và server
   báo khớp nguồn. Kiểm lại bản đang mở và revision sau khi chờ lượt lưu
   hiện tại hoàn tất. Bỏ lượt dùng revision đã xác nhận. Sau quyết định,
   cập nhật bản server và ba trường metadata ảnh cùng revision vào bản
   mở, theo cách M2 đang giữ chữ chưa lưu. Gặp `409`, mời kiểm tra bản đã lưu.

**RED/GREEN.** Dùng fixture API thật để tạo lượt M3 đã lưu cho một cảnh.
Trên `dev`, ca browser đỏ vì chưa đọc/xem được lượt đó từ editor. Cùng ca
sau sửa kiểm PNG, giữ đúng ảnh M3, bỏ ảnh xem thử mà ảnh đang giữ vẫn còn,
reopen và nguồn cũ không thể giữ lại. Thêm ca guard cho response legacy
và snapshot sai kiểu. Dùng fixture auth hiện có để kiểm đường PNG M3 có
Bearer trong chế độ Google và ảnh cũ rời màn hình khi đổi phiên.

## PR 12B — Tạo ảnh theo yêu cầu qua stream

Nhánh `feat/ff-sb-12-screenplay-image-generation` từ `origin/dev` đã có
PR 12A. Dự toán 320–460 dòng thêm và xóa, gồm test và tài liệu.

1. Thêm nút **Tạo một hình phác** và chỉ dẫn khoảnh khắc tùy chọn. Tác giả
   bấm nút để bắt đầu. Dùng `run` cho bước lưu ngắn. Sau `persist()`, lấy
   nguồn từ `autosave.getSnapshot().saved`. Chỉ gửi khi buffer đã lưu,
   đúng dự án, kịch bản và cảnh có hành động. Gửi revision đã xác nhận và
   `request_id` mới qua `streamProjectOperation` với kind
   `screenplay-sketches`. Tái dùng nhãn các bước phác M2. Khóa nút tạo khi
   đang gửi, có lượt pending, kết quả chưa rõ hoặc đã đủ 20 lượt.
2. Giữ một lượt đang theo dõi tại `Workspace`, gắn với project và ID cảnh
   lúc bấm. Sau bước lưu, chạy stream ngoài `busy` toàn editor. Tác giả
   vẫn đổi cảnh, viết, tự lưu và bấm Lưu. Hiện trạng thái ở mục ảnh và giữ
   guard thoát trang/đăng xuất khi còn chữ chưa lưu.
3. Kiểm kết quả stream đúng dự án và đúng request đã gửi. Dùng `run` cho
   bước `autosave.inspect()` ngắn để chờ PUT đang chạy và tránh gửi PUT
   trong lúc GET. Cập nhật baseline từ GET, giữ chữ đã gõ và bỏ qua kết
   quả khi phiên hoặc dự án đã đổi. Khi mất stream hoặc chưa thể đọc lại, cho tác
   giả **Kiểm tra lượt ảnh đã lưu** bằng GET. Nếu thấy pending, tác giả có
   thể bỏ lượt. Nút tạo mở lại sau khi đọc thành công và dự án hết pending.
   Mỗi lượt ảnh mới cần thao tác chủ động.

### Giữ autosave khi revision tăng vì ảnh

Checkpoint và kết quả ảnh đều tăng revision. Kết quả muộn vẫn có thể tăng
revision sau khi tác giả bỏ lượt. Việc tắt lịch autosave cũng để ngỏ nút
Lưu thủ công. Xử lý ngay ở lần lưu bị từ chối để hai thao tác dùng chung
quy tắc bảo toàn chữ.

- Sau một `PUT` mới bị từ chối với `409`, tái dùng GET ở `ProjectAutosave`
  hiện có. Cho lưu lại phần chữ tối đa một lần nếu cùng dự án và baseline,
  revision server mới hơn, có lượt M3 mới hoặc tiến độ lượt M3 thay đổi,
  và `sameEditableContent` vẫn khớp. Điều kiện cuối bảo vệ cả chữ lẫn quyết
  định giữ, bỏ và nhận phương án từ tab khác.
- Dùng `acknowledgeSave(current, baseline, remote)` để giữ cả chữ trong
  PUT vừa bị từ chối lẫn chữ gõ thêm. Cập nhật baseline rồi tạo `save_id`
  mới với revision vừa xác nhận. Giữ quy tắc IME hiện có. Chỉ áp dụng với
  lần lưu chữ thông thường. Phục hồi PUT chưa rõ kết quả và xung đột thực
  đi theo luồng hiện có. Một lần lưu lại vẫn bị từ chối thì dừng và giữ
  buffer cho tác giả.

**RED/GREEN.** Sau PR 12A, cùng ca browser đỏ ở nút tạo. Sau sửa, sửa chữ
rồi bấm tạo, kiểm request dùng revision vừa lưu. Giữ response tại trình
duyệt sau khi backend đã cập nhật revision. Đổi sang cảnh B và gõ, xác
nhận B lưu được qua API trước khi thả response ảnh A. Ảnh vẫn thuộc A.
Mô phỏng mất phản hồi sau khi backend lưu lượt, kiểm GET tìm lượt cũ và
số lần POST tạo ảnh giữ đúng một lần. Tái dùng `ui_workspace_fixture.py`
và `FakeImageProvider`. Trong `autosave.cjs`, kiểm `409` chỉ do lượt M3
cho lưu lại chữ mới nhất một lần. Khi có sửa từ tab khác, mất phản hồi
PUT hoặc lần lưu lại bị từ chối, ca kiểm xác nhận buffer vẫn còn và giữ
nguyên các assertion hồi quy hiện có.

## Gate cho mỗi PR

- Rebase nền đã merge, chạy cùng test RED/GREEN trên đúng SHA. Checkout
  sạch, SQLite và ảnh tạm, đặt `PYTHON_DOTENV_DISABLED=1` trước khi chạy backend.
- Chạy browser liên quan và `pnpm typecheck && pnpm lint && pnpm test && pnpm build && git diff --check`.
  Smoke MFLUX thật của PR 11 chạm timeout 180 giây. Ca frontend dùng PNG
  tổng hợp để chứng minh luồng hiển thị và phục hồi lỗi.
- Đếm additions + deletions dưới 500 cho PR 12A và 12B. Dùng
  [mẫu 12A](screenplay-core-beta/pr-12-body.md) và
  [mẫu 12B](screenplay-core-beta/pr-12b-body.md). Mở vào `dev` rồi squash
  merge khi CI xanh trên đúng SHA. HA-03 tiếp tục từ 12B.

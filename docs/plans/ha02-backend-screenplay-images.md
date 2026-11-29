# HA-02 backend — Tạo ảnh từ cảnh kịch bản đã lưu

Baseline `origin/dev` tại `76e6b7e1a0ef1f6584e314532d0f19fb4b7ffbba` đã có
Auth 1–3 và HA-01. Beta giữ SQLite. Mục tiêu là cho tác giả chủ động tạo
một ảnh phác từ một cảnh M3 đã lưu, xem thử, rồi quyết định giữ hoặc bỏ.

## Nền có thể tái dùng

- `screenplay_image_source.py` đã capture `ScreenplayImageSource` gồm
  revision, kịch bản đóng băng và ID cảnh M3. Model xác nhận cảnh có hành
  động đã viết và nối với đúng cảnh M2 trong dàn cảnh đóng băng.
- `scene_sketches.py` đã lưu checkpoint trước khi gọi ảnh, ghi kết quả vào
  project mới nhất và phục vụ PNG qua đường dẫn có kiểm quyền. `MfluxSceneProvider`,
  `SceneImageStore`, `projects.project_stream` và Auth 3 dùng lại được.
- Trên baseline, 38 test HA-01, ảnh M2 và auth đã đạt với SQLite/ảnh tạm,
  dotenv tắt và provider giả.

## Hợp đồng backend

Tạo ảnh qua `POST /api/projects/{project_id}/screenplay-sketches/stream`
trong router hiện có, theo đường frontend đang dùng cho M2. Tái dùng
`SketchRequest` với `revision`, `request_id`, `scene_id` là ID `ScriptScene`
và `instructions` tùy chọn.
Backend tự capture nguồn từ project đã qua kiểm quyền. Request chỉ nhận
các trường của schema. PR 12 sẽ lưu sửa đổi đang chờ trước khi gửi revision
đã được API xác nhận. Lượt tạo ảnh chỉ bắt đầu từ thao tác của tác giả.

1. Tìm lượt cùng `request_id` trong dự án trước khi kiểm revision hiện tại.
   Sau lỗi mạng, đọc lại dự án để kiểm lượt đã ghi. Nếu gửi lại đúng
   payload, nhận kết quả đã ghi. Cùng ID nhưng khác cảnh, revision nguồn
   hoặc instructions là xung đột. Request mới sai revision hoặc cảnh
   không hợp lệ dừng trước khi gọi provider.
2. Capture nguồn HA-01 và lưu lượt `pending` bằng optimistic save. Chỉ
   request đã lưu thành công mới gọi provider. Một lần tạo dùng một model
   call. Nếu hai request đồng thời, lần thua checkpoint nhận lỗi xung đột
   rồi đọc lại dự án để kiểm kết quả đã ghi.
3. Tận dụng pipeline ảnh M2 cho gọi provider, kiểm PNG và ghi kết quả bằng
   `ProjectStore.update`. Chỉ cập nhật lượt mang ID đó. Sửa kịch bản khi chờ
   ảnh vẫn được giữ. Lượt đã bỏ vẫn là `discarded` khi ảnh trả muộn.
   Tiến trình local có thể vẫn chạy sau khi tác giả bỏ lượt. Lỗi cấu
   hình, timeout, ảnh hỏng hoặc lỗi lưu tệp được ghi vào
   lượt để tác giả kiểm lại. Lượt `pending` sau gián đoạn có thể bỏ thủ
   công. Một lần tạo mới sau lỗi cần thao tác chủ động và ID mới.
4. GET `/{sketch_id}/image` dưới prefix `/screenplay-sketches` phục vụ PNG
   của lượt `ready` thuộc dự án.
   POST `/{sketch_id}/keep` hoặc `/discard` dùng `RevisionRequest`. `keep`
   chỉ nhận ảnh `ready`, tệp kiểm được và nguồn còn khớp theo helper HA-01.
   Lượt mới chỉ là bản xem thử. Ảnh đã giữ chỉ đổi khi tác giả giữ ảnh khác
   hoặc bỏ đúng ảnh đó. Ảnh `ready` từ nguồn cũ còn xem được để đối chiếu.

Giữ hợp đồng `project_stream`. Middleware auth và kiểm schema từ chối
trước khi mở stream. Sau khi mở, lỗi nguồn, revision hay provider kết thúc
bằng event `error` trong NDJSON. Các route giữ, bỏ và đọc dùng HTTP thông
thường. Frontend dùng GET dự án để kiểm trạng thái khi mất stream.

Lưu `screenplay_sketches` riêng trong JSON project. Mỗi lượt có metadata
ảnh theo dạng M2 và một `source` HA-01 đầy đủ. Dùng map
`selected_screenplay_sketches` theo ID cảnh M3 và trả
`applicable_screenplay_sketch_ids` tính khi trả response cho bước frontend,
dùng quy tắc so toàn kịch bản của HA-01. Đổi cảnh khác cũng
làm ảnh thuộc phiên bản cũ. Ảnh vẫn giữ đúng cảnh đã tạo và tác giả có thể
mở lại để đối chiếu.
Giữ hợp đồng M2, dùng mặc định rỗng cho các trường mới, loại metadata M3 khỏi
`dataset_snapshot`. Giữ SQLite hiện có và lưu PNG bằng `SceneImageStore`.

## Prompt và giới hạn lượt tạo

Tạo prompt từ heading và các khối hành động của cảnh đích đúng thứ tự đã
lưu. Lấy ràng buộc tác giả từ ngữ cảnh đóng băng. `instructions` là yêu cầu
phác một khoảnh khắc trong phần đã viết. Prompt ghi rõ yêu cầu phác phải
tuân theo hành động đã lưu và ràng buộc của tác giả.

Tái dùng khung nét chì của M2 và ghi `prompt_version` riêng. Formatter M3
chỉ lấy chi tiết hình ảnh từ cảnh kịch bản đích. Diễn tiến, địa điểm và
chỉ dẫn dàn cảnh M2 có thể đã lệch với M3 dù cùng nằm trong snapshot. Giữ
toàn bộ snapshot, gồm thoại và phần M2, để đối chiếu nguồn. Việc duyệt ảnh
vẫn thuộc về tác giả.

Tái dùng MFLUX local đã pin trên `dev` với một khung 768×432, tối đa 8 MiB,
timeout model 180 giây và khóa một tiến trình ảnh. Áp dụng giới hạn của
M2 cho M3: tối đa 20 lượt M3 mỗi dự án và một lượt M3 `pending` mỗi dự án.
Luồng dùng cache local, một lần gọi mỗi lượt và chi phí API ảnh bằng 0.
Smoke với model thật dùng một cảnh tổng hợp nếu runtime đã sẵn sàng. Chất
lượng ảnh và độ sẵn sàng của runtime thật cần ghi riêng so với kết quả CI.

## Kiểm chứng và chia PR

- **RED/GREEN.** Trên `dev`, chủ sở hữu POST `/stream` cho cảnh M3 đã lưu
  nhận `422` từ route stream tổng quát vì chưa đăng ký route M3. Cùng
  test trên nhánh sửa phải nhận kết quả
  NDJSON và đọc được PNG. Fixture đặt M2 là mở thư, M3 là để thư nguyên
  niêm phong. Provider phải nhận hành động M3 và ràng buộc đã lưu, còn
  hành động M2 và cảnh bên cạnh vắng mặt trong prompt. Provider giả đọc
  lại project lúc được gọi để xác minh checkpoint `pending` đã có nguồn
  HA-01. Dùng `TestClient`, middleware thật, verifier giả và SQLite/ảnh tại
  `tmp_path`. Checkout sạch, đặt `PYTHON_DOTENV_DISABLED=1` trước pytest.
- **Hồi quy.** Giữ nguyên test M2 và HA-01. Kiểm A tạo và đọc được ảnh, B
  bị từ chối trước khi mở stream hoặc đọc PNG. Kiểm revision cũ, nguồn do
  client gửi, replay/conflict, lỗi provider, và cập nhật text khi chờ ảnh.
  Lượt bỏ trong lúc chạy không được phục vụ PNG khi ảnh trả muộn. Ảnh nguồn
  cũ còn đọc được, `keep` bị từ chối và ảnh đang giữ không đổi. Kiểm mở lại
  project cũ và lưu tiếp qua API. Chạy toàn bộ
  backend và `pnpm typecheck && pnpm lint && pnpm test && pnpm build && git diff --check`.
- **PR 11** từ `feat/ff-sb-11-scene-image-generation` vào `dev`. Mục tiêu
  khoảng 400–470 dòng thêm và xóa, tính code, test và docs. Ưu tiên một PR
  hoàn chỉnh cho vòng tạo–xem–giữ/bỏ. Nếu diff lên 500 dòng, tách 11A thành
  tạo–đọc PNG–bỏ lượt để có đường thoát khỏi `pending`, và 11B
  (`feat/ff-sb-11-screenplay-image-selection`) thành chọn ảnh và kiểm nguồn
  còn khớp. Mỗi PR dưới 500 dòng, có RED/GREEN riêng và build độc lập.
  Tạo mẫu PR riêng cho từng phần nếu tách. PR 12 frontend chờ đủ backend.
  Đếm additions + deletions trước khi mở, đối chiếu diff/base/head rồi
  squash merge khi CI xanh trên đúng SHA.

PR 12 phụ trách panel và trạng thái người dùng nhìn thấy. HA-03 phụ trách
bản đọc/PDF có ảnh. Phạm vi backend HA-02 tập trung vào nguồn, lượt tạo và
quyết định ảnh của tác giả.

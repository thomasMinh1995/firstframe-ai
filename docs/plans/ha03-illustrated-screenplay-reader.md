# HA-03 — Đọc kịch bản kèm ảnh đã giữ

Baseline `origin/dev` tại `3b4a028d43a4d71a7e6e774f0dbcd91c11cbe16e` đã có
HA-02 backend và frontend. Thêm tùy chọn **Đọc kèm ảnh đã giữ** trong
`ScreenplayReading`. Mặc định mở bản chữ. Tái dùng bộ chọn bản hiện tại và
lịch sử, cùng phần xem lại bản đã chọn. PR 14 phụ trách PDF có ảnh.

## Quy tắc ghép ảnh với bản đọc

| Tình huống | Nguồn ảnh |
| --- | --- |
| Xem bản đang lưu hoặc một bản lịch sử | Backend đối chiếu đúng snapshot đang đọc và trả map ảnh M3 đã giữ. |
| Xem lại một bản đã chọn | Lấy ID ảnh đã đóng băng trên chính `ScreenplaySelection`. |
| Mở bản chọn cũ chưa có danh sách ảnh | Đọc văn bản. |
| Ảnh đã bỏ, metadata/tệp thiếu hoặc PNG lỗi | Báo tại cảnh và tiếp tục đọc chữ theo đúng thứ tự. |

Đối chiếu theo quy tắc HA-01. `screenplay_content()` bỏ đúng
`Screenplay.version`, `Screenplay.source_revision` và `source_outline.version`.
Giữ ID kịch bản, thứ tự cảnh/khối, heading, thoại, khoảng trắng, dàn cảnh
đóng băng và provenance. Backend chỉ nhận ảnh `ready`, có `asset_id`,
đang được giữ trong `selected_screenplay_sketches` và có
`source.target_scene_id` đúng cảnh. Sửa cảnh khác cũng làm nguồn ảnh
thuộc bản trước. Bản đọc lịch sử đối chiếu với chính snapshot lịch sử.

Ví dụ cùng một cảnh có hai ảnh đã tạo ở bản A và B. Tác giả chọn bản đọc A
khi đang giữ ảnh A. Sau khi tác giả chuyển sang giữ ảnh B, bản đọc A đã
chọn vẫn tham chiếu A. Nếu tác giả bỏ ảnh A, bản đọc A báo ảnh đó không
còn khả dụng. Liên kết và phần chữ của bản đã chọn vẫn được giữ.

## Nối vào luồng hiện có

1. **Đối chiếu nguồn tại backend.** Dùng chung một hàm cho
   `GET /api/projects/{project_id}/screenplay-illustrations?source_version_id=...`
   và `POST /screenplay-selections`. Hàm nhận snapshot đã được chọn trong
   dự án và gọi `screenplay_image_source_matches()`. GET trả ba trường
   `revision`, `source_version_id` và `screenplay_sketch_ids`. Chỉ đọc
   một bản theo yêu cầu. Frontend tải map khi bật ảnh và gắn response
   với project, nguồn và revision đang xem. Response đến muộn của bản
   khác hoặc revision khác được bỏ qua.
2. **Đóng băng ID khi tác giả chọn nguồn.** Lưu
   `screenplay_sketch_ids: {scene_id: sketch_id}` cùng snapshot chữ trong
   `ScreenplaySelection`, dưới optimistic save hiện có. Map mặc định
   rỗng cho lựa chọn cũ. Request POST vẫn gồm revision, ID yêu cầu và
   ID nguồn. Replay theo cùng yêu cầu giữ nguyên bản đã chọn. Backend
   chỉ lưu tham chiếu. Quyền truy cập và việc bỏ ảnh theo route PNG HA-02.
3. **Gắn lần chọn với thứ tác giả vừa thấy.** Dùng nút chọn nguồn hiện có.
   Trong chế độ kèm ảnh, chỉ cho chọn khi GET đã đối chiếu đúng nguồn và
   revision đang mở. `selectReadScreenplay` giữ kiểm chữ hiện có. Thêm
   kiểm revision đã xem trước POST. Nếu revision đã đổi sau bước lưu
   hoặc backend trả `409`, tác giả xem lại bản với ảnh mới. Chỉ dùng lại
   bản chọn cũ khi chữ và map ảnh đều trùng với bản vừa xem. Chế độ chữ
   tái dùng bản chọn theo quy tắc hiện có. Nút tải ở bước này xuất PDF chữ.
4. **Hiện ảnh trong renderer chữ hiện có.** `ScreenplayReading` truyền
   map ảnh tùy chọn cho `SavedScript`. Mỗi cảnh tải `SketchImage` bằng
   route M3. Phần xem lại dùng đúng map đã lưu, kiểm ID lượt thuộc cảnh
   và trạng thái hiện tại trước khi tải. Báo ảnh không còn khả dụng nếu
   map trỏ đến lượt đã bỏ, asset thiếu hoặc ảnh lỗi. Thứ tự chữ lấy trực
   tiếp từ `script.scenes`. Đổi bản hoặc tắt ảnh thu hồi Blob URL.

Cập nhật kiểu và validation response để dữ liệu cũ thiếu trường ảnh vẫn
đọc được. Kiểm map ảnh chỉ chứa ID hợp lệ và thuộc cảnh trong bản chọn.
Map là dữ liệu server, bên ngoài payload lưu chữ. `SavedScript` dùng
được cả ở chế độ chữ, theo cùng hợp đồng hiện có. Beta dùng SQLite và
PNG theo đường dẫn dự án.

## Kiểm chứng

- **RED/GREEN backend.** Ca mới kiểm GET ảnh và POST chọn nguồn cho cùng
  bản A ở cùng revision trả cùng map. Ca đỏ trên `dev` ở hợp đồng chưa có.
  Fixture có ảnh M2, ảnh M3 chỉ xem thử và ảnh giữ thuộc nguồn B. Kiểm địa
  chỉ ảnh gắn đúng ID cảnh, quyền A/B trên cả GET mới và PNG, từ chối map
  do client gửi và từ chối revision cũ. Replay và đọc lại lựa chọn sau
  khi đổi chữ hoặc giữ ảnh B vẫn giữ tham chiếu A.
- **RED/GREEN browser.** Đọc A và B cùng một ID cảnh, có lời thoại và hơn
  một cảnh. Toggle kèm ảnh hiện đúng A, giữ thứ tự cảnh/khối và chữ. Đổi
  sang B trong lúc GET bản A đang chờ để kiểm map cũ bị bỏ qua. Đổi ảnh
  đang giữ sau GET và trước POST, kiểm xung đột buộc đọc lại. Đọc lại bản
  chọn A sau khi chọn B, rồi thử bỏ ảnh A hoặc mô phỏng PNG 404. Kiểm thông
  báo và chữ ở cảnh còn nguyên. Mở đọc/bật ảnh chỉ phát sinh request đọc.
- Kiểm nguồn chỉ đổi bộ đếm vẫn khớp, đổi hành động/thoại/phần khác của
  kịch bản hoặc provenance thì lệch. Chạy lại hồi quy editor, bản đọc chữ
  và PDF chữ. Dùng checkout sạch, SQLite/ảnh tạm, provider và auth giả,
  `PYTHON_DOTENV_DISABLED=1` trước khi chạy backend.

## PR và giới hạn dòng

Ưu tiên **PR 13** `feat/ff-sb-13-illustrated-reader`, vào `dev`. Dự toán
340–460 dòng thêm và xóa, gồm test, mẫu PR và tài liệu. Nếu vượt 499 dòng,
tách phần đối chiếu backend, lưu map và test API thành **13A** trên nhánh
`feat/ff-sb-13-screenplay-image-bindings`. Phần bản đọc và test browser là
**13B** trên nhánh reader sau khi 13A vào `dev`. Mỗi phần có RED/GREEN riêng,
build độc lập và dưới 500 dòng. PR 14 dùng hợp đồng ảnh từ nhánh đã merge.

Trước mỗi PR chạy full backend, browser liên quan và
`pnpm typecheck && pnpm lint && pnpm test && pnpm build && git diff --check`.
Ghi SHA và nguyên nhân RED/GREEN, điền [mẫu PR 13](screenplay-core-beta/pr-13-body.md),
đếm additions + deletions và squash merge vào `dev` khi CI xanh.

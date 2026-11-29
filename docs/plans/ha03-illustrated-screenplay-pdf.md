# HA-03 — Xuất PDF kịch bản kèm ảnh

PR 14 lấy từ `origin/dev` tại `2fceb2cf4dbf8d5cb20c49ca76061a0cbef97003`
(đã xác minh ngày 29/11/2026). PR #145 đã lưu chữ và
`screenplay_sketch_ids` cùng nhau trong `ScreenplaySelection`. Khi triển khai,
fetch lại `dev` trước khi tạo nhánh `feat/ff-sb-14-illustrated-pdf`.

## Hành vi cần đạt

Trong **Kịch bản đã chọn để xuất**, giữ nút tải PDF chữ. Hiện thêm
**Tải PDF kèm ảnh** khi bản đang chọn có ít nhất một ID ảnh đã đóng băng.
Thao tác gọi GET với ID bản đã chọn tại thời điểm bấm, kể cả khi editor
đang có sửa chưa lưu. Tùy chọn đọc kèm ảnh vẫn chỉ điều khiển bản đọc.
Nút **Chọn bản đã đọc & tải PDF** tiếp tục tải PDF chữ.

| Trạng thái khi tải PDF kèm ảnh | Nội dung PDF |
| --- | --- |
| Cảnh có ảnh đã đóng băng, lượt M3 đúng cảnh, còn `ready` và PNG hợp lệ | Đặt ảnh dưới tiêu đề cảnh, giữ tỷ lệ và toàn bộ phần chữ. |
| Có ID đóng băng nhưng bản ghi, asset hoặc PNG thiếu/lỗi, sai cảnh, chưa sẵn sàng hoặc đã bỏ | Ghi “Ảnh minh họa đã chọn không còn khả dụng.” dưới tiêu đề cảnh. Vẫn xuất đủ chữ và các ảnh hợp lệ ở cảnh khác. |
| Cảnh chưa từng có ID đóng băng | Xuất chữ của cảnh, không thêm ghi chú. |
| Bản cũ hoặc bản có map rỗng | Chỉ hiện nút PDF chữ. Nếu gọi API với tùy chọn ảnh, trả đúng PDF chữ và tên tệp hiện có. |

Nếu bản chọn A lưu ảnh A rồi tác giả giữ ảnh B, PDF của bản A vẫn dùng A
khi A còn khả dụng. Sau khi thao tác bỏ A đã lưu, lần xuất mới ghi chú tại
cảnh đó, kể cả khi PNG của A vẫn còn trên đĩa. Nếu mọi ảnh đã đóng băng
đều thiếu, PDF vẫn tải được với các ghi chú. Tác giả chọn một bản đọc mới
để lưu bộ ảnh khác.

## Thay đổi theo đường gọi hiện có

1. **API.** Mở rộng GET
   `/api/projects/{project_id}/screenplay-selections/{selection_id}/pdf`
   bằng query tùy chọn `include_images=true`; mặc định giữ hợp đồng PDF chữ.
   Dùng quyền chủ dự án và tra `selection_id` hiện có. Lấy chữ từ
   `selection.screenplay`. PR #145 đã đối chiếu nguồn khi lưu lựa chọn.
   Duyệt cảnh theo snapshot, lấy `sketch_id` từ
   `selection.screenplay_sketch_ids[scene.id]` và tra theo ID trong
   `project.screenplay_sketches` của cùng dự án. Chỉ đọc file khi
   `source.target_scene_id` đúng cảnh, trạng thái là `ready` và có
   `asset_id`. Dùng `get_image_store().read(project.id, asset_id)` để đọc
   và kiểm PNG. Bắt riêng `OSError` và `ProviderRequestError` tại lần
   đọc của từng cảnh. Map truyền vào renderer có bytes cho ảnh hợp lệ
   và `None` cho ID đã đóng băng nhưng thiếu. Cảnh không có ID vắng key.
   Lượt PDF chữ và map rỗng dùng đường render cũ, không đọc PNG.
2. **Dàn trang.** Mở rộng `render_pdf(selection)` bằng tham số ảnh tùy chọn.
   Dùng `Image` của ReportLab từ bytes đã kiểm. Giới hạn theo chiều rộng
   vùng chữ và giữ tỷ lệ 768:432. Tính chiều cao đã wrap và khoảng cách
   của tiêu đề, ảnh/ghi chú, tên người nói đã xuống dòng và tối đa hai
   dòng đầu khối chữ. Dùng `CondPageBreak` với nhóm đó khi vừa vùng in
   của một trang trống, tính cả đệm frame. Nếu nhóm quá cao, thử giữ
   tiêu đề cùng ảnh/ghi chú. Nếu vẫn quá cao, để các khối chảy qua trang
   theo thứ tự tiêu đề → ảnh/ghi chú → chữ. Dùng `ScriptText` hiện có
   để chia thoại dài và lặp tên người nói. PDF kèm ảnh có map đóng băng
   dùng hậu tố `-kem-anh.pdf`, kể cả khi mọi ảnh thiếu. Giữ nguyên cách
   dàn trang, tên, header và lỗi của PDF chữ.
3. **Giao diện.** Thêm tùy chọn tải ở `ScreenplayReading`, truyền cùng
   `selectionId` qua callback của `ScreenplayEditor` và `Workspace`.
   `downloadScreenplayPdf` tái dùng GET xác thực, kiểm tra blob/filename
   và giải phóng URL. Chỉ thao tác tải kèm ảnh gửi query mới. Thêm lời
   giải thích ngắn cạnh nút về ghi chú tại cảnh nếu ảnh không còn khả dụng.
   Giữ nút PDF chữ để tác giả có thể tải lại trực tiếp.

Toàn bộ lượt tải chỉ đọc. Không ghi dự án, sửa map, lưu thêm bản PDF,
gọi AI, thêm dependency, migration hoặc endpoint mới.

## RED/GREEN và nghiệm thu

- **API.** Dùng các fixture thật của `test_screenplay_pdf.py` và
  `test_authentication.py` với SQLite/ảnh tạm và provider giả. Ca RED gọi
  query mới trên `dev` rồi dùng `pypdf` kiểm ảnh nhúng và tên tệp; trên
  baseline query chưa có tác dụng. GREEN cùng assertions. Giữ A và
  chọn bản, rồi giữ B ở cùng cảnh và cùng nội dung chữ. Tải theo ID lựa
  chọn cũ và kiểm màu pixel của A. Sửa chữ đang viết và tải lại để kiểm
  text snapshot. Bỏ A khi PNG vẫn còn trên đĩa, hoặc làm thiếu/hỏng PNG
  ở ca riêng. Kiểm đúng một ghi chú ở cảnh A, ảnh khác còn nguyên, cảnh
  chưa có ảnh chỉ có chữ. Kiểm map rỗng của dữ liệu cũ, quyền đọc của
  chủ dự án, người ngoài không tải được, export không tăng revision
  hoặc chạy provider. Chạy lại test PDF chữ cũ nguyên assertions, gồm
  kiểm byte, font và quyền.
- **Chromium.** Bổ sung vào bài `screenplay-image-panel.browser.cjs`
  đã lên CI. RED vì thiếu nút tải có ảnh. GREEN tải cả hai kiểu cho đúng
  ID bản đã chọn, kiểm URL và tên tệp. Tải bản cũ khi editor có chữ
  chưa lưu không buộc lưu trước. Kiểm request do nút tải phát sinh là
  GET, tách khỏi autosave đang chạy. Kiểm nút tải kèm ảnh khi toggle đọc
  ảnh đang tắt. API phụ trách xác minh ảnh nhúng và fallback.
- **Phân trang.** Dùng hai ca có thoại dài, tên người nói nhiều dòng và
  các mốc câu đánh số. Ca gần cuối trang còn chỗ cho tiêu đề và ảnh
  nhưng thiếu chỗ cho đầu thoại. Xác nhận cả cụm sang trang mới và phần
  thoại còn lại chảy qua trang. Ca tiêu đề dài hợp lệ khiến cả cụm vượt
  một trang trống. Kiểm trang đầu vẫn có nội dung cảnh nếu phần tiêu đề
  vừa, ảnh đi sau tiêu đề và chỉ xuất hiện một lần. Dùng parser kiểm đủ
  mốc theo thứ tự và lặp tên người nói trên mỗi trang có thoại. Render
  fixture để xem lề ảnh, ghi chú ảnh thiếu và chỗ nối thoại.
- **Gate.** Hai checkout sạch, `PYTHON_DOTENV_DISABLED=1`, SQLite/PNG
  tạm, không dùng `.env`. Ghi SHA/lệnh/lý do RED và GREEN.
  Chạy full pytest, Chromium liên quan và
  `pnpm typecheck && pnpm lint && pnpm test && pnpm build && git diff --check`.

## PR và giới hạn dòng

Ưu tiên **một PR**, dự toán 330–450 dòng kể cả code, test và docs.
Đếm additions + deletions trên diff với `dev`; trần **499**. Nếu vượt,
tách API/renderer và test PDF cho **14A** trên
`feat/ff-sb-14-illustrated-pdf-api`. **14B** thêm nút tải và test browser
trên `feat/ff-sb-14-illustrated-pdf` từ `dev` sau khi 14A merge.
Mỗi phần có RED/GREEN riêng, build độc lập và dưới 500 dòng.

Điền [mẫu PR 14](screenplay-core-beta/pr-14-body.md) cùng issue thật trước
khi mở. Base `dev`, kiểm CI đúng SHA và squash merge sau khi xanh.

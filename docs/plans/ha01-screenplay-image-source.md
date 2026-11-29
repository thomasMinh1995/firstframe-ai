# HA-01 — Nguồn ảnh từ kịch bản đã lưu

Beta giữ SQLite. Nền Auth 1–3 đã merge vào `dev` tại `d4c2b6a`.
PR 10 dùng nhánh `fix/screenplay-image-source` từ nền đó. Điều kiện mở PR
gồm kiểm thử API với SQLite tạm và các kiểm tra theo kế hoạch beta.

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
- `backend/tests/test_screenplay_image_source.py`: năm ca kiểm hợp đồng
  nguồn với snapshot tổng hợp.
- `backend/tests/test_authentication.py`: một ca qua FastAPI `TestClient`
  với fixture `signed_in`, middleware thật và `ProjectStore` tại `tmp_path`.
  Lưu và đọc lại kịch bản qua API, capture từ bản vừa đọc, sửa cảnh qua API
  rồi kiểm snapshot giữ nội dung cũ và phát hiện bản mới đã khác.

Test mới trước/sau cùng assertions: sửa bản live không làm đổi snapshot;
ID cảnh M3 khác ID dàn cảnh; counter-only còn khớp; đổi khối/thoại/speaker,
thứ tự, ý đồ/provenance hoặc script ID thì không khớp. ID lạ/revision cũ,
chưa có hành động không tạo nguồn; cảnh khác chưa hoàn tất không chặn.
Test ảnh M2 cũ vẫn giữ nhãn/nguồn và không thành ảnh của M3 sau khi sửa.

Chạy RED/GREEN cùng ca API trên `dev` và nhánh HA-01. Giữ hồi quy quyền
A/B, lưu sai revision, ảnh M2 và PDF chữ. Chạy toàn bộ backend cùng
typecheck, lint, test, build frontend và diff check. Checkout sạch, đặt
`PYTHON_DOTENV_DISABLED=1` trước pytest. SQLite và ảnh nằm trong thư mục
tạm, dùng verifier và provider giả.

Mở PR vào `dev` dưới 500 dòng thêm và xóa, tính cả test và docs. Squash
merge khi CI xanh trên đúng SHA. HA-02 nối helper nguồn vào lượt tạo ảnh.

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

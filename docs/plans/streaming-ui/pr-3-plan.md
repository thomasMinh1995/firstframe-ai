# Streaming UI 03 · Bộ đọc sự kiện NDJSON

Tính năng `feat/stream-event-reader` → `dev` tại `3525303296bfa636a61e4e96122daea0c1f6db5d` · [#693](https://github.com/thomasMinh1995/firstframe-ai/issues/693) · Sau #688 đã squash tại `8caccf02` · [Tiêu chí](pr-3-body.md). Dự toán 405 dòng. Trần 499 dòng thêm và xóa.

Tách đọc NDJSON khỏi nghiệp vụ dự án. Giữ v1 mặc định. V2 chỉ khi gọi tường minh, kiểm meta và thứ tự trước khi phát sự kiện cho bên nhận. Không bật endpoint, giao diện hay khối xem tạm mới.

## Kiểm tra

Chạy ca meta v2 và hủy bằng signal ngoài trên nền cũ rồi trên bản sửa. Từ frontend chạy `pnpm typecheck && pnpm lint && pnpm test && pnpm build && git diff --check`. Thử Chrome với provider giả và SQLite riêng. Tự review diff, đối chiếu số dòng và kiểm mọi job CI trên SHA cuối.

## Bằng chứng

- Đỏ trên `3525303296` khi chạy `node --test-name-pattern="v2 across" tests/stream-protocol.cjs "$out"` với thư mục TypeScript đã biên dịch. Meta hợp lệ bị từ chối. Hủy trước header vẫn để request chạy và trả lỗi kết nối.
- Xanh với 8 ca `stream-protocol.cjs`, `progress.cjs`, `streaming-checkpoint.cjs` và chuỗi kiểm chung (49 bộ). Đo im lặng ngắt sau 45,01 giây. Có dòng trắng mỗi 15 giây thì nhận được kết quả sau 47,55 giây. Cắt từng byte rồi giải mã UTF-8 sau khi tìm LF, nhận cả JSON cuối không có LF. Trần 32 MiB một dòng, 64 KiB cho sự kiện điều khiển. Đã thử bản phát triển có 20 phần, mỗi phần 10.000 ký tự tiếng Việt và dòng quá trần.
- Tham số cuối của `streamProjectOperation` nhận `{version:2, requestId, signal, onMeta}`. Lấy ID từ body nếu có. Cùng POST chấp nhận v1. V2 đối chiếu 64 số gần nhất, phát lại cũ hơn hoặc thiếu số thứ tự trả `StreamProtocolError` để đối chiếu. `cancelled` cần khả năng cancel. Checkpoint v2 cần khả năng checkpoint. Sự kiện preview chờ PR riêng.
- `node tests/streaming-acceptance.browser.cjs` đạt 16/16, `node tests/stream-metrics.browser.cjs 1` đạt 5 luồng. Thử thêm phản hồi của fixture Làm rõ, Story plan, Góp ý và Viết và sửa qua v1 và lớp bao v2 giả lập. Mỗi lượt chỉ một POST. Loại kết quả đổi ID. Chưa có server v2.
- `pnpm test:browser:screenplay-mobile` đạt 56/56. QA cổng 3334/8334. Ở `f14962d`, `node tests/first-story-plan-adoption.browser.cjs` mất tiêu điểm nút nhận phản hồi trước Enter. Trên nền `35253032` ở 3834/8834, làm chậm khung hình 38 ms tái hiện lỗi tại 320 px. Chờ điều hướng mobile sẵn sàng sau reload và giữ tiêu điểm đã chọn trong bản viết. Không đổi timeout. Đạt 9/9 lượt giả lập khung hình chậm. Thử riêng Tab và Enter ở 320, 390 và 1440 px, viền tiêu điểm rõ, gửi đúng một POST. `node tests/story-plan-checkpoint-focus.browser.cjs` đạt cả ba và 768 px.
- Thử route Làm rõ cho thấy tên nội bộ `analyze` khác `clarify` trong URL. Meta đúng từng bị từ chối. Sau sửa, chỉ nhận đúng thao tác trên URL. Đã đối chiếu cả 4 loại với kho SQLite của PR 4, kiểm 839 vị trí cắt luồng và cả trường hợp callback báo lỗi hoặc hủy.

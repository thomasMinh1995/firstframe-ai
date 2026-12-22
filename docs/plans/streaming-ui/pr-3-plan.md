# Streaming UI 03 · Bộ đọc sự kiện NDJSON

Tính năng `feat/stream-event-reader` → `dev` tại `3525303296bfa636a61e4e96122daea0c1f6db5d` · [#693](https://github.com/thomasMinh1995/firstframe-ai/issues/693) · Sau #688 đã squash tại `8caccf02` · [Tiêu chí](pr-3-body.md). Dự toán 405 dòng. Trần 499 dòng thêm và xóa.

Tách đọc NDJSON khỏi nghiệp vụ dự án. Giữ v1 mặc định. V2 chỉ khi gọi tường minh, kiểm meta và thứ tự trước khi phát sự kiện cho bên nhận. Không bật endpoint, giao diện hay khối xem tạm mới.

## Kiểm tra

Thêm `tests/stream-protocol.cjs`, chạy trên code nền. Kỳ vọng parser cũ từ chối meta v2 và không hủy theo signal ngoài. Sau sửa chạy lại cùng ca và `progress.cjs`, `streaming-checkpoint.cjs`. Thử giao diện qua SI-03 và ca mobile 320, 390 px với Chrome, provider giả và SQLite riêng.

Chạy `pnpm typecheck && pnpm lint && pnpm test && pnpm build && git diff --check` từ frontend. Đối chiếu diff và số dòng với GitHub, tự review và kiểm mọi job CI trên SHA cuối trước bàn giao.

## Bằng chứng

- Đỏ trên `3525303296` khi chạy `node --test-name-pattern="v2 across" tests/stream-protocol.cjs "$out"` với thư mục TypeScript đã biên dịch. Meta hợp lệ bị từ chối. Hủy trước header vẫn để request chạy và trả lỗi kết nối.
- Xanh với 8 ca `stream-protocol.cjs`, `progress.cjs`, `streaming-checkpoint.cjs` và chuỗi kiểm chung (49 bộ). Dòng trắng đặt lại hạn im lặng 45 giây. Cắt từng byte rồi giải mã UTF-8 sau khi tìm LF, nhận cả JSON cuối không có LF. Trần 32 MiB một dòng, 64 KiB cho sự kiện điều khiển. Đã thử bản phát triển có 20 phần, mỗi phần 10.000 ký tự tiếng Việt và dòng quá trần.
- Tham số cuối của `streamProjectOperation` nhận `{version:2, requestId, signal, onMeta}`. Lấy ID từ body nếu có. Cùng POST chấp nhận v1. V2 đối chiếu 64 số gần nhất, phát lại cũ hơn hoặc thiếu số thứ tự trả `StreamProtocolError` để đối chiếu. `cancelled` cần khả năng cancel. Checkpoint v2 cần khả năng checkpoint. Sự kiện preview chờ PR riêng.
- `node tests/streaming-acceptance.browser.cjs` đạt 16/16, `node tests/stream-metrics.browser.cjs 1` đạt 5 luồng. Thử thêm phản hồi của fixture Làm rõ, Story plan, Góp ý và Viết và sửa qua v1 và lớp bao v2 giả lập. Mỗi lượt chỉ một POST. Loại kết quả đổi ID. Chưa có server v2.
- `pnpm test:browser:screenplay-mobile` đạt 56/56. Dùng bản QA riêng đổi cổng 3034/8034 thành 3334/8334 vì cổng đang bận. Sau suite, bài nhận khung hết thời gian chờ thanh điều hướng khi tải lại. Chạy riêng với fixture mới, giữ nguyên giới hạn. `first-story-plan-adoption.browser.cjs` đạt 320, 390, 1440 px, `story-plan-checkpoint-focus.browser.cjs` đạt cả ba và 768 px. Giữ giao diện và luồng bàn phím cũ.
- Thử route Làm rõ cho thấy tên nội bộ `analyze` khác `clarify` trong URL. Meta đúng từng bị từ chối. Sau sửa, chỉ nhận đúng thao tác trên URL. Đã đối chiếu cả 4 loại với kho SQLite của PR 4, kiểm 839 vị trí cắt luồng và cả trường hợp callback báo lỗi hoặc hủy.

# PR 16 · Cho đọc trước phương án trong Viết & sửa
P0 · `feat/assistant-live-preview` → `dev` · Sau PR 8 và [#764](https://github.com/thomasMinh1995/firstframe-ai/pull/764) · [Kế hoạch và cách chạy](https://github.com/thomasMinh1995/firstframe-ai/blob/feat/assistant-live-preview/docs/plans/streaming-ui/pr-16-plan.md)

Trợ lý hiển thị từng khối hoàn chỉnh dưới nhãn **Bản đang tạo · Chưa lưu**. Chỉ yêu cầu xem trước cho lượt Sửa v2 khi bật cờ client. Máy chủ quyết định khả năng xem trước và dừng độc lập.

- [x] Trong *Vải đầu mùa*, thấy câu “Ngồi xuống ăn với mẹ đi.” trước khi provider trả phần cuối. Bản viết vẫn giữ “Mẹ cảm ơn con đã đi mua vải.” Đúng lượt, dự án, kịch bản, phiên bản nguồn và cảnh. Bản tạm không có nút áp dụng, không ghi tự động, lịch sử hay PDF.
- [x] Đã thử thu gọn, chuyển cảnh, đổi ngôn ngữ, quay lại, chuyển dự án, thu hồi, dừng, lỗi và mất kết nối. Kiểm tra lại lấy đúng kết quả đã lưu. Khi không hỗ trợ, giữ tiến độ và chờ kết quả cuối.
- [x] Chỉ đối chiếu sau khi đã lưu phương án. **Quay lại** giữ bản cũ. Thay nguồn hoặc đổi rồi khôi phục nội dung phương án buộc xem lại. **Dùng phương án và lưu** chỉ đổi phần đã xác nhận. Hoàn tác khôi phục đúng các cảnh trước đó.

## Bằng chứng
Trên `b812a6ee09991556a18f1a31d52f86794aa0170f`, `node tests/assistant-preview.browser.cjs` báo “Missing readable blocks while provider is held”. Khôi phục chữ cũ sau khi đổi phương án từng làm nút nhận bật lại. `stream-metrics.cjs` chưa ghi nhận được mốc đọc trước kết quả. Sau sửa, cả ba ca đều đạt. Đã sửa thêm nút duy nhất bị hẹp ở 320 px khi server hỗ trợ xem trước nhưng không cho dừng.

Bật xem trước đạt 18/18 tình huống, 18 lần gọi provider giả, 13 lần nhận và 13 lần hoàn tác. Đọc lại SQLite tạm xác nhận 18 bản chọn PDF còn nguyên. Chạy lại với `--off` trên bản build không đặt cờ, không gửi tham số xem trước và vẫn nhận, hoàn tác được. Chưa bật với model thật.

Khi tự review, thử cho lời thoại đến sau hành động 350 ms đã làm bài kiểm đọc đủ hai khối quá sớm. Đã giữ riêng từng phần trong fixture. Kiểm hành động đầu trước khi cho gửi thoại, sau đó chờ đủ các khối theo phạm vi rồi đối chiếu nguyên văn khi kết quả vẫn đang chờ.

Chrome ở 320, 390 và 1280 px, Tab, Shift+Tab, Home, Enter, Escape, giảm chuyển động. Thử thêm 9 ca với 32 khối, giữ vị trí 83 px khi nhận thêm và mở lại. Tương phản chữ 15,08∶1, viền 4,27∶1 và tiêu điểm 6,47∶1.

- `pnpm typecheck && pnpm lint && pnpm test && pnpm build && git diff --check` trên Node 24, 51 bộ frontend, build 11/11. Đã kiểm `screenplay-contract.cjs`, `stream-renderer.cjs` và `stream-renderer.browser.cjs`.
- `pnpm test:browser:screenplay-mobile` đạt 56/56. `node tests/assistant-stop.browser.cjs --keyboard` đạt 14/14, thêm `--legacy` đạt 12/12.
- `node tests/ui-language.browser.cjs` với bộ chọn bật và `--disabled` khi tắt, `node tests/writing-language.browser.cjs` và `node tests/streaming-acceptance.browser.cjs` đều đạt. Đủ 16 ca SI theo SI-05. Chrome từng ngắt tải localhost, đã chạy lại cả bộ thành công trên cổng QA 3184/8184.
- Từ backend chạy `python -m pytest -q tests/test_qwen_probes.py tests/test_stream_preview.py tests/test_structured_stream.py tests/test_screenplay_writing.py tests/test_screenplay_review.py tests/test_screenplay_revisions.py tests/test_stream_protocol.py tests/test_stream_blocks.py tests/test_stream_control.py tests/test_stream_operations.py` đạt 224 ca. Tắt dotenv, dùng fixture riêng trên loopback.
- Từ gốc đối chiếu `git diff --check origin/dev...HEAD` và `git diff --numstat origin/dev...HEAD`. Tổng 487 dòng thêm và xóa, gồm tài liệu.

**Quay lui** bằng cách bỏ `NEXT_PUBLIC_SCREENPLAY_PREVIEW` rồi build lại. Cờ này mặc định tắt.

Closes #762

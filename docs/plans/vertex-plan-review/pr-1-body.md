# Giữ lý do khi góp ý đề cương bị chặn

Refs #630

`fix/plan-review-unsafe-diagnostics` → `dev` · Fix · [Kế hoạch #630](https://github.com/thomasMinh1995/firstframe-ai/issues/630) · Thực tế +429 / −7 = 436 dòng.

## Mục tiêu

Tác giả biết vì sao FirstFrame chưa thể hiển thị góp ý và tiếp tục làm việc trên đề cương đã lưu. Phạm vi bao gồm góp ý riêng, checkpoint tạo đề cương và bước `plan_review` của tạo nháp. Không thay đổi prompt hoặc điều kiện chấp nhận góp ý.

- [x] Thêm fixture hư cấu và kiểm hai backend Gemini giả lập. Giữ HTTP 502 của `/review`, mã trong sự kiện lỗi cuối của `/review/stream` trên HTTP 200 và `critic_error_code` ở checkpoint.
- [x] Giữ `unsafe_suggestion` ở đúng mục công việc khi có bằng chứng, kể cả khi một cảnh khác cũng có cảnh báo. Tương thích dữ liệu cũ và trường hợp hủy.
- [x] Thông báo Việt/Anh đúng bản, giữ góp ý hợp lệ trước đó và không công khai nội dung bị từ chối. Mã lạ dùng thông báo hiện có.

## Kiểm thử

- [x] RED trên `5c4ef7f89048a959c91ff94885a02d09bfaeef48`. Hai ca tạo nháp nhận `review_unavailable` và cả sáu ca giao diện mất mã. 16 ca API trực tiếp và streaming đã đạt từ đầu.
- [x] GREEN với `python -m pytest -q` cho 10 tệp hồi quy trong plan và `tests/test_plan_review_constraints.py` (307/307). Kiểm 502, sự kiện lỗi NDJSON, sai nguồn, thiếu căn cứ, giữ bản cũ, số lần gọi và cảnh báo từng bước.
- [x] Đạt `pnpm typecheck && pnpm lint && pnpm test && pnpm build && git diff --check` với 47 bộ test frontend. Chạy thêm 255 ca backend về tiến độ, khôi phục, ngôn ngữ, nguồn, lời thoại, điểm cắt và PDF.
- [x] Chrome 320/390/1440 × 900 px với `node tests/first-story-plan-adoption.browser.cjs`. Mở lại, chọn bản và góp ý riêng qua Enter. Thử tạo nháp có cả lỗi ở cảnh, đổi ngôn ngữ và đọc lại bằng Tab, Space, Enter. Focus thấy rõ, tương phản chữ 6,80:1. Không tự gửi lại. Đạt 56/56 ca `pnpm test:browser:screenplay-mobile`.
- [x] SQLite riêng, không nạp `.env`, không gọi Vertex AI hay thay đổi billing. Khi hoàn tác, giữ khả năng đọc bản ghi có mã mới.

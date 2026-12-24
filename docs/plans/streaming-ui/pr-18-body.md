# PR 18 · Đọc luồng Gemini và kiểm tra phản hồi cuối cho phương án sửa kịch bản
P0 · `feat/gemini-screenplay-stream` → `dev` · Sau #741, #756 và #766 · [Kế hoạch và cách kiểm](https://github.com/thomasMinh1995/firstframe-ai/blob/feat/gemini-screenplay-stream/docs/plans/streaming-ui/pr-18-plan.md)

Trợ lý đọc `streamGenerateContent?alt=sse` của Gemini Developer theo từng sự kiện. Kiểm chặn từng khung và chỉ nhận một ứng viên kết thúc bằng `STOP` với JSON đúng schema. Giữ hạn mức, deadline, phân loại 429/503, usage và trace.
Chỉ bật `FIRSTFRAME_GEMINI_STREAM=true` cùng `FIRSTFRAME_GEMINI_PREVIEW_MODEL` khớp đúng tên model đã xác minh có thể hiển thị sớm. Để trống tên nếu chỉ kiểm duyệt ở cuối. Vertex và cấu hình chưa xác minh vẫn dùng tiến độ và kết quả hoàn chỉnh. Tắt cờ riêng để quay lui. Mặc định tắt. Cả hai nhánh dùng cùng tệp `provider_stream.py` để có thể ghép riêng vào `dev`.

- [x] Đã kiểm tách từng byte UTF-8, nhiều sự kiện trong một lần đọc, usage sau STOP và kết quả khớp v1. Không phát phần suy luận, chữ ký hoặc khóa. Thiếu ứng viên, nhiều ứng viên, SAFETY, MAX_TOKENS, EOF sớm, dữ liệu hỏng hoặc bị chặn muộn đều không tạo phương án sẵn sàng.
- [x] Đã kiểm qua API và SQLite. Một POST, hai khối xem tạm. Khi lỗi muộn, thu hồi khối và đánh dấu phương án thất bại. Chỉ kết quả hợp lệ mới được áp dụng. Bản gốc giữ nguyên.
- [x] Chỉ dùng dữ liệu mẫu và transport mô phỏng cho Gemini. Chưa gọi dịch vụ có tính phí và chưa xác minh model thực tế nào để bật xem trước.

**Đỏ → xanh** trên `ad101f858a8c2a8a0bab3301506ca481e2c7c19c`. Chạy `python -m pytest -q tests/test_gemini_stream.py`. Trước sửa, `test_early_sse_then_checked_result` vẫn nhận `generateContent`. Sau sửa đạt 30/30 ca, tổng 511 ca pytest liên quan đạt.

**Đo ở adapter** với transport giả giữ phần cuối 120 ms. Có 30 lượt hoàn tất và 30 lượt hủy. Mỗi lượt một POST và đóng đúng một lần. P50/p95 tính bằng ms đến văn bản đầu 39,10/114,86, khối đầu 47,03/141,28, hoàn tất 223,20/337,37 và từ khi dừng đến khi báo hủy 126,03/206,44.

**Kiểm chung** dùng `PYTHON_DOTENV_DISABLED=1`, SQLite và dataset tạm. Đạt `npm ci`, `pnpm typecheck && pnpm lint && pnpm test && pnpm build && git diff --check`, 51 bộ và 11 trang.

**Trình duyệt** đạt 18 ca `assistant-preview.browser.cjs`, 56 ca `pnpm test:browser:screenplay-mobile` ở 320/390 px và 16 ca `streaming-acceptance.browser.cjs` không lọc. Thêm 4 ca Chrome qua adapter Gemini với HTTP giả, gồm SAFETY muộn và hủy. Đổi cổng QA sang 3184/8184. Chạy lại đủ 56 ca sau khi fixture khởi động chậm và Chrome đóng ở lần thử trước.

**Diff** đã kiểm `git diff --check origin/dev...HEAD`, `git diff --numstat origin/dev...HEAD`. Tổng 487 dòng thêm và xóa gồm tài liệu.

Closes #768

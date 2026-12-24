# PR 17 · Đọc luồng Ollama khi tạo phương án sửa kịch bản
P0 · `feat/ollama-screenplay-stream` → `dev` · Sau #741, #756 và #766 · [Kế hoạch và cách kiểm](https://github.com/thomasMinh1995/firstframe-ai/blob/feat/ollama-screenplay-stream/docs/plans/streaming-ui/pr-17-plan.md)

Trợ lý nhận từng khối trực tiếp từ NDJSON của `/api/chat`. Giữ schema, prompt, `think`, model, nhiệt độ, `num_ctx`, `num_predict` và hạn chót. Chỉ chuyển `message.content` cho bộ đọc. Dừng hoặc kết thúc sẽ đóng kết nối của đúng lượt.
Chỉ bật thử với `FIRSTFRAME_OLLAMA_STREAM=true` khi đã bật xem trước ở Trợ lý v2 và các cờ chung trong kế hoạch. Tắt cờ riêng để quay lui. Các lượt không đủ điều kiện vẫn dùng đường đồng bộ. Mặc định tắt. Cả hai nhánh dùng cùng tệp `provider_stream.py` để có thể ghép riêng vào `dev`.

- [x] Đã giữ dòng cuối để kiểm khối đầu, so `StructuredResult` với v1 và đếm đúng một POST. Từ chối EOF sớm, lỗi, dữ liệu quá lớn, không đúng JSON, kết thúc lặp hoặc bị cắt. Đã kiểm khi luồng im lặng và khi chỉ gửi suy luận.
- [x] Đã kiểm qua API và SQLite. Một POST, hai khối xem tạm. Khi lỗi muộn, thu hồi khối và đánh dấu phương án thất bại. Chỉ kết quả hợp lệ mới được áp dụng. Bản gốc giữ nguyên.
- [x] Thử thêm với `qwen2.5:7b` cục bộ và dữ liệu mẫu *Vải đầu mùa*. Lượt thành công có văn bản đầu sau 41,01 s, khối đầu sau 45,65 s và đúng hai khối sau 49,60 s. Ở lượt dừng, adapter báo hủy sau 286,5 ms. Đây là hai lượt đơn trên máy tải cao, mỗi lượt một POST.

**Đỏ → xanh** trên `ad101f858a8c2a8a0bab3301506ca481e2c7c19c`. Chạy `python -m pytest -q tests/test_ollama_stream.py`. Trước sửa, `test_one_post_before_final` vẫn nhận `stream=false`. Sau sửa đạt 24/24 ca, tổng 434 ca pytest liên quan đạt.

**Đo ở adapter** với transport giả giữ phần cuối 120 ms. Có 30 lượt hoàn tất và 30 lượt hủy. Mỗi lượt một POST và đóng đúng một lần. P50/p95 tính bằng ms đến văn bản đầu 40,25/138,15, khối đầu 49,71/188,53, hoàn tất 231,47/420,55 và từ khi dừng đến khi báo hủy 127,73/255,14.

**Kiểm chung** dùng `PYTHON_DOTENV_DISABLED=1`, SQLite và dataset tạm. Đạt `npm ci`, `pnpm typecheck && pnpm lint && pnpm test && pnpm build && git diff --check`, 51 bộ và 11 trang. Chạy lại nguyên bộ sau một lần pnpm con hết thời gian.

**Trình duyệt** đạt 18 ca `assistant-preview.browser.cjs`, 56 ca `pnpm test:browser:screenplay-mobile` ở 320/390 px và 16 ca `streaming-acceptance.browser.cjs` không lọc. Đã chạy lại toàn bộ SI sau sự cố khởi động và timeout ở ca heartbeat. Thêm 4 ca Chrome qua adapter Ollama với HTTP giả và 7 ca kiểm socket thật trên loopback.

**Diff** đã kiểm `git diff --check origin/dev...HEAD`, `git diff --numstat origin/dev...HEAD`. Tổng 451 dòng thêm và xóa gồm tài liệu.

Closes #767

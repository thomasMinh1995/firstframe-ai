# SEC-05 · Hạn mức AI và hàng đợi bản nháp

- Issue [#261](https://github.com/thomasMinh1995/firstframe-ai/issues/261).
- Nhánh `feat/ai-usage-limits`, base `dev`, SHA `7746763bd5a0d56b8cf24e632f46a0acad0ed703`.
- Dự toán 250–400 dòng thêm và xóa. Độc lập với thay đổi ghi dataset và các PR cập nhật dependency.

## Nghiệm thu

- Backend chạy một tiến trình. Mặc định tối đa 12 lượt khởi động tác vụ AI mỗi phút theo UID Google, chỉnh được bằng `AI_REQUESTS_PER_MINUTE`. Các route sync và stream chia hạn mức. Quá hạn trả 429 và `Retry-After`.
- Giữ 2 worker và giới hạn tổng 4 lượt bản nháp đang chạy hoặc chờ. Kiểm ngay trong giao dịch tạo hoặc tiếp tục. Khi đầy trả 503 và `Retry-After`. Đọc lại lượt đã tạo bằng cùng mã yêu cầu vẫn hoạt động.
- Tác giả tiếp tục đọc, lưu và hủy dù hết hạn mức. Local giữ quy tắc truy cập hiện có và dùng cùng giới hạn hàng đợi bản nháp.

## Kiểm chứng

- Trên baseline chạy `tests/test_authentication.py::test_signed_in_ai_requests_share_a_per_user_quota` và `tests/test_draft_runs.py::test_full_draft_queue_preserves_admission_and_retry_state`. Kỳ vọng RED vì API tiếp tục chấp nhận lượt AI và tạo bản nháp khi đã đầy.
- RED đã xác nhận cả hai endpoint trên trả 200. Sau sửa, hai ca đều xanh. Kiểm thêm lỗi khi worker từ chối, bảo đảm lượt vẫn có thể tiếp tục.
- Sau sửa, chạy lại kiểm thử bằng tài khoản và provider giả, SQLite và dataset tạm, dotenv tắt. Chạy toàn bộ backend và `pnpm typecheck && pnpm lint && pnpm test && pnpm build && git diff --check` từ frontend. Tự review và kiểm cả bốn job CI trên đúng head.

Kết quả tại checkout cách ly: backend 964 passed và 1 skipped. Chạy lại 81 ca auth và draft sau khi bổ sung ca worker từ chối. Cả 31 suite frontend và các cổng kiểm đều xanh.

CI trên head đầu phát hiện CORS ghi đè header tên tệp PDF. Xác nhận RED với kiểm thử PDF từ origin được phép. Công bố cả `Content-Disposition` và `Retry-After` qua CORS và kiểm lại hai header.

Sau sửa CORS: 32 ca auth/PDF xanh, backend 965 passed và 1 skipped. Cả chuỗi kiểm frontend xanh.

## Cập nhật theo dev sau PR #288

- Hợp nhất `dev` tại `2b6a222d612b6b4e8362e158ad74853061c8957c` vào nhánh PR. Giữ hạn mức ở route tạo khung truyện và giữ hành vi lưu bản đề xuất riêng với `proposal_only=true` cho cả JSON lẫn NDJSON.
- Hai ca `test_plan_proposal_respects_quota_without_adopting` RED trên `dev` tại `2b6a222`. Route tiếp tục trả 200 sau khi dùng hết hạn mức thử; kỳ vọng 429 và `Retry-After`. Các ca dùng tài khoản, provider giả và SQLite tạm.
- GREEN sau khi xử lý xung đột. Hai ca mới cùng kiểm tra hạn mức dùng chung và giới hạn hàng đợi đều đạt.
- `pnpm typecheck && pnpm lint && pnpm test && pnpm build && git diff --check` đạt trên cây merge cách ly, gồm 34 suite frontend.

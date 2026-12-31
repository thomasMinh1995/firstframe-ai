# PR 2 · Chặn gửi lặp ngay tại API hiện có

Refs #353

Nhánh `feat/draft-503-continue` vào dev · Sau PR 1 · dự toán 345/499 dòng. SHA tham chiếu `cdb033107b21cbccf2e0ec253fc9964b39dc8d5d`. Cập nhật SHA nền thực tế trước khi chạy.

## Phạm vi

backend/app/api/routes/draft_runs.py, api/schemas/draft_runs.py và draft_progress.py.

Thêm một hàm kiểm điều kiện dùng cho brief và giao dịch claim. Trả auto_continue_at tùy chọn khi đủ điều kiện. Thêm auto_503 mặc định false vào Continue. Nếu true, kiểm lại cờ, mốc giờ, chủ run, nguồn, revision, đúng một 503 trong calls, không có answers và tất cả chặn hiện có ngay trong store.change. Từ chối 409 nếu không còn hợp lệ. Tiếp tục tay và quota API giữ nguyên.

## Kiểm thử và nghiệm thu

Chưa có đường tự nối → trước hạn trả 409, đủ hạn chỉ một claim tăng revision và launch. Hai POST cùng revision, một tự động và một tay, chỉ một thắng. Kiểm cờ tắt, đổi nguồn, 503 thứ hai ở bước khác, call_limit, repair_refused, pending_turn, unknown_result và run cũ thiếu mốc. GET không gọi model.

```sh
(cd backend && PYTHON_DOTENV_DISABLED=1 python -m pytest -q tests/test_draft_unavailable.py tests/test_provider_checkpoint_recovery.py tests/test_draft_runs.py)
```

Áp dụng [ma trận, kiểm chung và cách khôi phục](plan.md). Trước khi mở PR ghi SHA, kết quả trước/sau, số dòng thực tế và bằng chứng đã lọc. Giữ cờ mặc định tắt. Chưa chạy.

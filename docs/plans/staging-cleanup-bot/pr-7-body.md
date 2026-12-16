## Task 04.1 · Tránh lỗi deploy khi QA giữ khóa bảo trì

Closes #493

Nhánh `fix/staging-maintenance-lock-retry` → `dev`, thuộc #428 sau #448. [Lượt lỗi 9bc6e88](https://github.com/thomasMinh1995/firstframe-ai/actions/runs/49825236064/job/153519288683) hết 20 giây chờ lúc QA giữ khóa.

- VM phân biệt xung đột khóa với lỗi thực. Runner chỉ thử lại khi SSH thành công và trả đúng một tín hiệu bận. Mỗi 30 giây kiểm lại HEAD của dev, tối đa 15 phút. Kiểm lại trước prepare. Báo hết hạn trong log và Summary.
- Nâng giới hạn job từ 30 lên 45 phút để dành thời gian chờ. Giữ nguyên WIF, quyền, lịch, main, các bước từ prepare trở đi và dọn cuối lượt. Không deploy thủ công.

### Kiểm tra cách ly

- RED tại `31cc0a2efd5b4e7e79e3210fde4bd7a8e7550c98` với `python3 -m unittest discover -s deploy/staging/tests -p test_lock_retry.py -v`. Năm lỗi gồm nhả khóa, timeout, hủy và hai tình huống dev đổi SHA. SSH, quyền và checksum lỗi đã dừng đúng.
- GREEN cùng lệnh đạt 5/5 trên macOS và Docker Linux không mạng với flock thật, đồng hồ giả, SHA-256 qua sha256sum. Có thêm kiểm tra phản hồi thiếu, trùng và lỗi truyền.
- `python3 -m unittest discover -s deploy/staging/tests` đạt 64, 1 ca Docker dành cho GitHub Actions. Đạt actionlint, bash -n, ShellCheck. Checkout riêng, tắt dotenv và không truy cập DB.
- Frontend đạt `npm ci --offline --no-audit --no-fund` và `pnpm typecheck && pnpm lint && pnpm test && pnpm build && git diff --check` với 40 bộ test.
- `git diff --check origin/dev...HEAD` đạt. Tổng diff 208 dòng trên 6 tệp (204 thêm, 4 xóa).

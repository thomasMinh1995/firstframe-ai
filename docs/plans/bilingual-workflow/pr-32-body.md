# Giữ tiếng của nháp khi tạm dừng hoặc tiếp tục

Closes #584

Giai đoạn 2 · [Công việc 32](giai-doan-2.md) · `fix/draft-run-writing-target` → `dev` · nền thực hiện `acb2edb41262a7ad13182cc66a993871d11e4b60` · sau PR 30, 31 · dự toán 435 dòng.

Lưu `target_language` khi tạo lượt, dùng cho bản tạm, từng cảnh, góp ý và tiếp tục. Khi nhận nháp, lấy đích đã lưu làm `writing_language` của phiên bản. Đưa phiên bản chính sách vào cấu hình tương thích. Giữ khoá phát lại và điều kiện chặn nhận nháp đã lỗi thời. Phạm vi chính gồm api/routes/draft_runs.py, application/draft_run_store.py, draft_workflow.py, draft_progress.py.

- Kiểm thử theo [quy ước](giai-doan-1.md) — P · test_draft_runs.py, test_draft_progress.py, test_provider_checkpoint_recovery.py, test_completed_critic_failures.py.
- **RED dự kiến** — Lượt auto đang chờ có thể đổi tiếng khi mở lại hoặc mất dấu đích trong bước viết.
- **GREEN cần đạt** — Đổi UI hay thiết lập của bản làm việc không đổi lượt đã tạo. Giữ được dữ liệu cũ khi cấu hình lệch, không phát lại lượt chưa rõ và không nhận nhầm nháp.
- [x] RED trên `2edbce8` với `pytest -q tests/test_draft_writing_target.py` có 11 ca lỗi. GREEN chạy lại cùng 12 tệp liên quan đạt 298 ca, gồm phục hồi SQLite, timeout, 429/503, mức trần cuộc gọi, gián đoạn, xung đột khởi tạo và nhận bản. Nguồn đã chốt được kiểm qua ID, revision, ý tưởng, lựa chọn và đích. Thử xóa mã đích, đổi cấu hình khi đang xếp hàng, sửa câu trả lời và chuyển tiếng ở thẻ khác. Không tự gán mã qua GET, không chạy lại khi thiếu bằng chứng, không đưa khóa kiểm nguồn ra API.
- [x] CI trình duyệt ở `39e4fbd` hết thời gian chờ bước 3 của hướng dẫn sau khi chuyển UI sang Anh. Thử riêng 5 lượt ở mỗi độ rộng 320, 390 và 1440 px đạt 15/15 khi chờ tiêu đề nhận tiêu điểm ở hai bước đầu. Giữ kiểm tra bàn phím và toàn bộ kỳ vọng cũ. Đã chạy lại chuỗi frontend, Chrome và 52 ca kịch bản trên điện thoại.
- [x] Sau khi đủ 4 job trên `70eadb9`, đồng bộ `dev` qua #607. Phần đã rà soát giữ nguyên. Trên `acb2edb`, thêm bộ Gemini backend và probe giả lập, đạt 332 ca. Đã chạy lại kiểm tra frontend, bàn phím và 52 ca trên điện thoại.
- [x] Đã chạy `pnpm typecheck && pnpm lint && pnpm test && pnpm build && git diff --check` trong worktree cách ly, không nạp .env. Chrome kiểm tra bộ chọn bằng bàn phím ở 320, 390, 1440 px. `pnpm test:browser:screenplay-mobile` qua với SQLite tạm và provider giả, đổi cổng thử thành 3267/8267. Tổng +240 / −23. Xem SHA và kiểm tra CI tại PR.

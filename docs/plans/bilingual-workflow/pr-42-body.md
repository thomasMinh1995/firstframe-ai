# Khôi phục an toàn khi đầu ra sai tiếng

Closes #594

Giai đoạn 2 · [Công việc 42](giai-doan-2.md) · `fix/writing-language-recovery` → `dev` · nền thực hiện `f8967710c4b259a6f1aebcf638df65005e342c34` · sau PR 32–41 · dự toán 420 dòng.

Xử lý `generated_language_mismatch` trong HTTP, NDJSON và nháp tự động. Kiểm trước khi nhận đề xuất và hiển thị lý do theo tiếng giao diện. Chỉ cho thử lại bước phù hợp khi đã rõ trạng thái. Bổ sung số liệu tổng hợp phân biệt sai tiếng, thiếu bằng chứng, lỗi cấu trúc, nhà cung cấp và lượt bị dừng. Phạm vi chính gồm api/routes/projects.py, draft_runs.py, application/draft_workflow.py, Workspace.tsx, DraftRunPanel.tsx, workflow_tracing.py.

- Kiểm thử theo [quy ước](giai-doan-1.md) — P · test_plan_recovery.py, test_draft_unavailable.py, test_workflow_trace.py, test_completed_critic_failures.py, B · writing-language.browser.cjs.
- **RED dự kiến** — Lần gọi sai tiếng hoặc lỗi sau checkpoint hiển thị thành công, mất bản trước hoặc tự gửi lại.
- **GREEN cần đạt** — Lượt bị chặn giữ bản nền, người dùng thấy bước nào chưa hoàn tất và hành động an toàn. Sự kiện tới muộn không kích hoạt nhận bản. Không ghi lời thoại vào số liệu mới.
- [x] RED trên f896771 có 12 ca backend trượt. Trên 75a5519 client còn bỏ số cảnh và hiện chi tiết lỗi giả lập. GREEN trên f896771 có 590 ca backend gồm 12 ca mới và 32 ca ma trận QA, 46 bộ frontend. Kiểm nhận đề xuất qua PUT và POST sau khi bật thử nghiệm, giữ phần tự sửa, dàn cảnh trống sau lỗi, cảnh đã lưu và nháp hoàn chỉnh thiếu góp ý. Thống kê tách nhóm văn bản, lần gọi và lượt gián đoạn. Chrome chạm ở 320/390 và bàn phím ở 1440 px, đổi UI không gửi lại hay lộ chi tiết riêng.
- [x] Đã chạy `pnpm typecheck && pnpm lint && pnpm test && pnpm build && git diff --check` trong worktree cách ly, không nạp .env. Chrome kiểm tra bộ chọn bằng bàn phím ở 320, 390, 1440 px. `pnpm test:browser:screenplay-mobile` qua với SQLite tạm và provider giả, đổi cổng thử thành 3267/8267. Kiểm thêm writing-language.browser.cjs. Tổng +460 / −20. Xem SHA và kiểm tra CI tại PR.

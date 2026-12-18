# Góp ý cảnh và quay về nguồn

Closes #556

Giai đoạn 1 · [Công việc 18](giai-doan-1.md) · `feat/bilingual-screenplay-sources` → `dev` · nền thực hiện `eb68a0805894c673301d7f4186831290500f79b5` · sau PR 13, 16, 17 · dự toán 455 dòng.

Dịch nhãn nguồn, tác động, quyền tác giả và vùng cần đối chiếu, dùng ID thay cho thay thế chuỗi. Giữ nguyên lời nhận xét, gợi ý và trích dẫn trong bản đã lưu. Phạm vi chính gồm ScreenplayFeedback.tsx, screenplaySourceNavigation.ts, SourceComparison.tsx, sourceChanges.ts, provenance.ts.

- Kiểm thử theo [quy ước](giai-doan-1.md) — F · source-changes.cjs, B · screenplay-feedback.browser.cjs, screenplay-context.browser.cjs.
- **RED dự kiến** — Đổi UI làm mất liên kết tới lựa chọn tác giả hoặc hiển thị sai nhãn nguồn.
- **GREEN cần đạt** — Đi và về đúng cảnh, chọn đúng đoạn kể cả ký tự có dấu, không hiện nhãn cũ như phần lời góp ý, giữ lịch sử.
- [x] RED `source-changes.cjs` còn nhãn Việt ở bản Anh. GREEN `source-changes.cjs`, `screenplay-review-contract.cjs` giữ ID, nguồn ứng với cảnh, tên Bến xe, câu hỏi và trích dẫn. Bỏ thay thế câu trong nhãn cũ, tra theo trường và ID. Tách kiểm mã timeout trong dữ liệu và câu tiếng Việt phục hồi trên màn hình thay vì hiển thị tên ngoại lệ. Chrome với SQLite tạm cũng chạy thành công screenplay-feedback.browser.cjs cho 6 lượt góp ý giả lập, 3 độ rộng, lỗi provider, đối chứng nguồn và thử lại.
- [x] Đã chạy `pnpm typecheck && pnpm lint && pnpm test && pnpm build && git diff --check` trong worktree cách ly, không nạp .env. Chrome kiểm tra bộ chọn bằng bàn phím ở 320, 390, 1440 px. `pnpm test:browser:screenplay-mobile` qua với SQLite tạm và provider giả, đổi cổng thử thành 3167/8167. Tổng +264 / −92. Xem SHA và kiểm tra CI tại PR.

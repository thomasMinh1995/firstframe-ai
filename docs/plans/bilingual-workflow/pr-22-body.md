# Bản đã lưu và lịch sử

Closes #565

Giai đoạn 1 · [Công việc 22](giai-doan-1.md) · `feat/bilingual-saved-library` → `dev` · nền thực hiện `f5dc6bb6b9a9e151686d9477580cd23509401e52` · sau PR 12, 14, 16, 18 · dự toán 425 dòng.

Dịch tên phiên bản, thời điểm, chọn bản, phục hồi và xác nhận. Dùng bộ định dạng ngày chung cho mọi màn. Kiểm liên kết trực tiếp tới đúng phiên bản đã giữ. Phạm vi chính gồm SavedLibrary.tsx, ScreenplayVersions.tsx, Workspace.tsx, savedLibrary.css.

- Kiểm thử theo [quy ước](giai-doan-1.md) — B · saved-library.browser.cjs, screenplay-history-restore-link.browser.cjs.
- **RED dự kiến** — Bản lịch sử giao diện EN vẫn dùng nhãn hoặc định dạng ngày cố định.
- **GREEN cần đạt** — Giữ thứ tự, ID, thời điểm, đích mở và lịch sử khi đổi UI. Khôi phục không tự thay thiết lập dự án.
- [x] RED thiếu Current version trong bản đọc EN. GREEN `screenplay-selection-contract.cjs` và `scene-contract.cjs` kiểm thời gian hai locale, tên phim, lựa chọn phiên bản, ID và nguồn. Hộp xem hình giữ số cảnh để tự đổi nhãn.
- [x] Đã chạy `pnpm typecheck && pnpm lint && pnpm test && pnpm build && git diff --check` trong worktree cách ly, không nạp .env. Chrome kiểm tra bộ chọn bằng bàn phím ở 320, 390, 1440 px. `pnpm test:browser:screenplay-mobile` qua với SQLite tạm và provider giả, đổi cổng thử thành 3167/8167. Tổng +196 / −81. Xem SHA và kiểm tra CI tại PR.

# Trang chủ và dự án mẫu Việt – Anh

Closes #530

Giai đoạn 1 · [Công việc 06](giai-doan-1.md) · `feat/bilingual-landing-sample` → `dev` · nền thực hiện `515b3f6c7743e04a0e103678a72ec3d2c64f7613` · sau PR 02 · dự toán 430 dòng.

Đặt bộ chọn trước đăng nhập. Biên tập ví dụ Anh từ README, tách cảnh mở đầu buổi sáng và cảnh bếp buổi trưa. Dịch điều hướng, nút, mô tả ảnh, nội dung mẫu và đường về Workspace. Phạm vi chính gồm page.tsx, LandingPage.tsx, LandingExample.tsx, sample/page.tsx, sampleProject.ts, landing.css.

- Kiểm thử theo [quy ước](giai-doan-1.md) — F · landing-example.cjs, B · ui-language.browser.cjs.
- **RED dự kiến** — Thay cookie sang en vẫn hiện Bắt đầu viết, hoặc mẫu đổi mất cảnh mở đầu.
- **GREEN cần đạt** — Hai bản mẫu đúng trình tự, câu thoại và ảnh. Trang mẫu mở thẻ mới cùng tiếng, không tạo dự án hay gọi AI.
- [x] RED trên trang chủ với cookie en vẫn có tiêu đề tiếng Việt. GREEN bản Anh có tiêu đề riêng, hai lối Start writing, lời mời ăn vải và cảnh mẫu buổi sáng. Bốn bộ kiểm landing gốc đều đạt.
- [x] Đã chạy `pnpm typecheck && pnpm lint && pnpm test && pnpm build && git diff --check` trong worktree cách ly, không nạp .env. Chrome kiểm tra bộ chọn bằng bàn phím ở 320, 390, 1440 px. Tổng +131 / −38. Xem SHA và kiểm tra CI tại PR.

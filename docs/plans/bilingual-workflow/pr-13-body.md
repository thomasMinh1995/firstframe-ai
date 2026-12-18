# Đọc góp ý có nguồn ở hai giao diện

Closes #544

Giai đoạn 1 · [Công việc 13](giai-doan-1.md) · `feat/bilingual-story-feedback` → `dev` · nền thực hiện `e3826e20c3c7aca3f39dd91de6de4ec630a26723` · sau PR 12 · dự toán 420 dòng.

Thay uiLanguage cố định. Dịch nhãn điểm, loại so sánh, lời nhắc kiểm tra và nguồn hệ thống. Giữ nguyên ghi chú AI và chữ tác giả. Tách ánh xạ nhãn cũ khỏi việc tìm nguồn. Phạm vi chính gồm StoryResultCards.tsx, CardFeedback.tsx, ReviewPanel.tsx, AuthorIntentCard.tsx, revisionNotes.ts, Workspace.tsx.

- Kiểm thử theo [quy ước](giai-doan-1.md) — F · card-feedback.cjs, feedback-target-reading.cjs, B · revision-targets.browser.cjs, feedback-target-reading.browser.cjs.
- **RED dự kiến** — Bản góp ý tiếng Anh trên giao diện Việt bị đổi cả trích dẫn hoặc còn nhãn cố định.
- **GREEN cần đạt** — VI/EN dùng cùng ID và khoảng chọn. Chữ giống nhau ở hai mốc không đổi đích. Góp ý thiếu căn cứ và bản cũ vẫn phân biệt được.
- [x] RED `card-feedback.cjs` lỗi Kết thúc · 2 khi hiển thị EN. GREEN `card-feedback.cjs`, `feedback-target-reading.cjs` và `story-editor.cjs` so khớp ID, trích dẫn và ý đồ trên cả hai giao diện. Nhãn card đang chọn được dựng lại từ vị trí hiện tại.
- [x] Đã chạy `pnpm typecheck && pnpm lint && pnpm test && pnpm build && git diff --check` trong worktree cách ly, không nạp .env. Chrome kiểm tra bộ chọn bằng bàn phím ở 320, 390, 1440 px. Tổng +195 / −96. Xem SHA và kiểm tra CI tại PR.

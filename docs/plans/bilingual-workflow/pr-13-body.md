# Đọc góp ý có nguồn ở hai giao diện

Closes #___

Giai đoạn 1 · [Công việc 13](giai-doan-1.md) · `feat/bilingual-story-feedback` → `dev` · nền thực hiện `___` · sau PR 12 · dự toán 420 dòng.

Thay uiLanguage cố định. Dịch nhãn điểm, loại so sánh, lời nhắc kiểm tra và nguồn hệ thống. Giữ nguyên ghi chú AI và chữ tác giả. Tách ánh xạ nhãn cũ khỏi việc tìm nguồn. Phạm vi chính gồm StoryResultCards.tsx, CardFeedback.tsx, ReviewPanel.tsx, AuthorIntentCard.tsx, revisionNotes.ts, Workspace.tsx.

- Kiểm thử theo [quy ước](giai-doan-1.md) — F · card-feedback.cjs, feedback-target-reading.cjs, B · revision-targets.browser.cjs, feedback-target-reading.browser.cjs.
- **RED dự kiến** — Bản góp ý tiếng Anh trên giao diện Việt bị đổi cả trích dẫn hoặc còn nhãn cố định.
- **GREEN cần đạt** — VI/EN dùng cùng ID và khoảng chọn. Chữ giống nhau ở hai mốc không đổi đích. Góp ý thiếu căn cứ và bản cũ vẫn phân biệt được.
- [ ] Bằng chứng `___` · [kiểm tra chung](plan.md) `___` · thực tế `+___ / −___`, tổng ≤ 499 · tự rà soát và xác nhận CI trên SHA `___`.

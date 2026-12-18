# Trợ lý theo ngữ cảnh và hướng dẫn nhanh

Closes #540

Giai đoạn 1 · [Công việc 11](giai-doan-1.md) · `feat/bilingual-contextual-guide` → `dev` · nền thực hiện `5b855918f13bf1fe0c859063c2cf75b809dfd72f` · sau PR 08–10 · dự toán 390 dòng.

Trả khoá lời nhắc kèm đối số từ quy tắc, dịch tiêu đề, câu hỏi, đáp án, nhãn và hướng dẫn PDF tại chỗ. Giữ nguyên guideFacts và danh sách đích cho phép, kể cả đích language. Phạm vi chính gồm ContextualGuide.tsx, guideRules.ts, WorkspaceTools.tsx.

- Kiểm thử theo [quy ước](giai-doan-1.md) — F · contextual-guide.cjs, B · contextual-guide.browser.cjs.
- **RED dự kiến** — Cùng trạng thái ở giao diện EN vẫn trả lời bằng tiếng Việt.
- **GREEN cần đạt** — So từng GuideTarget qua hai tiếng, cả lưu lỗi, hết cảnh, thiếu PDF và chọn tay. Không dùng AI, không tự kích hoạt đích.
- [x] RED suggestNext trả tiêu đề tiếng Việt khi chọn en. GREEN tiêu đề, đường dẫn tới hành động và điều kiện xuất đúng, không truyền nội dung cá nhân vào quy tắc. Chrome đổi ngôn ngữ khi đang mở trợ lý, đi tiếp vào tour rồi thoát bằng Escape.
- [x] Đã chạy `pnpm typecheck && pnpm lint && pnpm test && pnpm build && git diff --check` trong worktree cách ly, không nạp .env. Chrome kiểm tra bộ chọn bằng bàn phím ở 320, 390, 1440 px. Tổng +182 / −71. Xem SHA và kiểm tra CI tại PR.

# Trợ lý theo ngữ cảnh và hướng dẫn nhanh

Closes #___

Giai đoạn 1 · [Công việc 11](giai-doan-1.md) · `feat/bilingual-contextual-guide` → `dev` · nền thực hiện `___` · sau PR 08–10 · dự toán 390 dòng.

Trả khoá lời nhắc kèm đối số từ quy tắc, dịch tiêu đề, câu hỏi, đáp án, nhãn và hướng dẫn PDF tại chỗ. Giữ nguyên guideFacts và danh sách đích cho phép, kể cả đích language. Phạm vi chính gồm ContextualGuide.tsx, guideRules.ts, WorkspaceTools.tsx.

- Kiểm thử theo [quy ước](giai-doan-1.md) — F · contextual-guide.cjs, B · contextual-guide.browser.cjs.
- **RED dự kiến** — Cùng trạng thái ở giao diện EN vẫn trả lời bằng tiếng Việt.
- **GREEN cần đạt** — So từng GuideTarget qua hai tiếng, cả lưu lỗi, hết cảnh, thiếu PDF và chọn tay. Không dùng AI, không tự kích hoạt đích.
- [ ] Bằng chứng `___` · [kiểm tra chung](plan.md) `___` · thực tế `+___ / −___`, tổng ≤ 499 · tự rà soát và xác nhận CI trên SHA `___`.

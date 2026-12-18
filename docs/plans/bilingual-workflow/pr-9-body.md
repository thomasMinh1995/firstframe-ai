# Đặt hai lựa chọn đúng chỗ trong Chất liệu

Closes #___

Giai đoạn 1 · [Công việc 09](giai-doan-1.md) · `feat/writing-language-control` → `dev` · nền thực hiện `___` · sau PR 04, 05, 08 · dự toán 420 dòng.

Đổi nhãn Ngôn ngữ đầu ra thành Ngôn ngữ sáng tác, giữ id response-language, đưa chọn tiếng trước Làm rõ. Dịch gợi ý nhập, giới hạn, thời lượng, câu hỏi còn mở, phát hiện chưa chắc và lối thử lại. Phạm vi chính gồm Workspace.tsx, BriefDuration.tsx, language.ts, ClarificationConversation.tsx, workspaceForms.css.

- Kiểm thử theo [quy ước](giai-doan-1.md) — F · clarification.cjs, B · clarification-language-recovery.browser.cjs, clarification-summary-focus.browser.cjs.
- **RED dự kiến** — Sau lỗi chọn tay, nút chuyển nhầm tới bộ chọn giao diện hoặc nhãn không theo UI.
- **GREEN cần đạt** — Focus đúng ô, giữ ý tưởng và câu trả lời, chọn không tự gửi AI. Đổi UI không ghi. Đổi lựa chọn dự án có tự lưu. Kiểm 0 và 3 câu hỏi cùng 120–420 giây.
- [ ] Bằng chứng `___` · [kiểm tra chung](plan.md) `___` · thực tế `+___ / −___`, tổng ≤ 499 · tự rà soát và xác nhận CI trên SHA `___`.

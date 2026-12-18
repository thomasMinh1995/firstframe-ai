# Đặt hai lựa chọn đúng chỗ trong Chất liệu

Closes #536

Giai đoạn 1 · [Công việc 09](giai-doan-1.md) · `feat/writing-language-control` → `dev` · nền thực hiện `0bba33728ca0cc24de46a1a4d54d73055f744066` · sau PR 04, 05, 08 · dự toán 420 dòng.

Đổi nhãn Ngôn ngữ đầu ra thành Ngôn ngữ sáng tác, giữ id response-language, đưa chọn tiếng trước Làm rõ. Dịch gợi ý nhập, giới hạn, thời lượng, câu hỏi còn mở, phát hiện chưa chắc và lối thử lại. Phạm vi chính gồm Workspace.tsx, BriefDuration.tsx, language.ts, ClarificationConversation.tsx, workspaceForms.css.

- Kiểm thử theo [quy ước](giai-doan-1.md) — F · clarification.cjs, B · clarification-language-recovery.browser.cjs, clarification-summary-focus.browser.cjs.
- **RED dự kiến** — Sau lỗi chọn tay, nút chuyển nhầm tới bộ chọn giao diện hoặc nhãn không theo UI.
- **GREEN cần đạt** — Focus đúng ô, giữ ý tưởng và câu trả lời, chọn không tự gửi AI. Đổi UI không ghi. Đổi lựa chọn dự án có tự lưu. Kiểm 0 và 3 câu hỏi cùng 120–420 giây.
- [x] RED không tìm thấy bộ chọn Writing language. GREEN Chất liệu phân biệt hai bộ chọn và hiện lựa chọn sáng tác trước thao tác AI khi bật cờ. Kiểm clarification.cjs, autosave.cjs và chuyển giao diện giữa lần lưu, giữ đúng dữ liệu thời lượng và ngôn ngữ dự án.
- [x] Đã chạy `pnpm typecheck && pnpm lint && pnpm test && pnpm build && git diff --check` trong worktree cách ly, không nạp .env. Chrome kiểm tra bộ chọn bằng bàn phím ở 320, 390, 1440 px. Tổng +143 / −59. Xem SHA và kiểm tra CI tại PR.

# Cho tác giả biết tiếng trước khi yêu cầu AI

Closes #585

Giai đoạn 2 · [Công việc 33](giai-doan-2.md) · `feat/writing-target-preview` → `dev` · nền thực hiện `___` · sau PR 09, 18, 21, 31, 32 · dự toán 415 dòng.

Hiện lựa chọn, tiếng sẽ dùng hoặc trạng thái cần chọn theo từng nguồn. Phân biệt đang lưu và đã lưu, chỉ báo đích mới khi máy chủ xác nhận. Giữ cảnh báo nguồn cũ, cho quay đúng trường. Không tạo thêm bộ chọn trong mỗi màn. Phạm vi chính gồm projectsApi.ts, sceneTypes.ts, screenplayTypes.ts, Workspace.tsx, sourceChanges.ts, DraftRunPanel.tsx.

- Kiểm thử theo [quy ước](giai-doan-1.md) — F · source-changes.cjs, autosave.cjs, B · writing-language.browser.cjs mới, clarification-language-recovery.browser.cjs.
- **RED dự kiến** — Với dàn cảnh Việt và dự án vừa đổi sang Anh, tác giả không biết lượt viết tiếp dùng tiếng nào.
- **GREEN cần đạt** — Dòng nhắc và request thực khớp. Lưu lỗi giữ sửa, không gửi bằng lựa chọn cũ. Đổi giao diện chỉ dịch lời nhắc. Khi thiếu dữ liệu hiển thị trạng thái chưa xác định.
- [ ] Bằng chứng `___` · [kiểm tra chung](plan.md) `___` · thực tế `+___ / −___`, tổng ≤ 499 · tự rà soát và xác nhận CI trên SHA `___`.

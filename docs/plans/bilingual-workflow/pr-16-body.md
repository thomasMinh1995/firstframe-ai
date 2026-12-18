# Trình viết và sửa kịch bản

Closes #___

Giai đoạn 1 · [Công việc 16](giai-doan-1.md) · `feat/bilingual-screenplay-editor` → `dev` · nền thực hiện `___` · sau PR 08, 14 · dự toán 465 dòng.

Chuyển nhãn vùng soạn, loại khối, thao tác tách, gộp, di chuyển và chuyển cảnh. Dịch placeholder và nhãn dành cho trình đọc màn hình. Giữ quy tắc nhập tiếng Việt. Phạm vi chính gồm ScreenplayEditor.tsx, ContinuousSceneEditor.tsx, ScriptSceneFields.tsx, screenplayEditing.ts, screenplayWriter.css.

- Kiểm thử theo [quy ước](giai-doan-1.md) — F · screenplay-editing-contract.cjs, input-events.cjs, B · screenplay-continuous.browser.cjs, resume-screenplay-scene.browser.cjs.
- **RED dự kiến** — Khi đang nhập, đổi UI làm tạo lại trình soạn hoặc đổi nội dung khối.
- **GREEN cần đạt** — Giữ thứ tự khối, vị trí chọn chữ, cuộn và bản sửa chưa lưu. Không nhận Enter trong lúc dùng bộ gõ, cả tên người nói và lời thoại dài vẫn đọc được.
- [ ] Bằng chứng `___` · [kiểm tra chung](plan.md) `___` · thực tế `+___ / −___`, tổng ≤ 499 · tự rà soát và xác nhận CI trên SHA `___`.

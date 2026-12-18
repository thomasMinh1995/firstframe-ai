# Trình viết và sửa kịch bản

Closes #550

Giai đoạn 1 · [Công việc 16](giai-doan-1.md) · `feat/bilingual-screenplay-editor` → `dev` · nền thực hiện `b4908a95aecd2621c5a936f45b8fb5aa3cc87c91` · sau PR 08, 14 · dự toán 465 dòng.

Chuyển nhãn vùng soạn, loại khối, thao tác tách, gộp, di chuyển và chuyển cảnh. Dịch placeholder và nhãn dành cho trình đọc màn hình. Giữ quy tắc nhập tiếng Việt. Phạm vi chính gồm ScreenplayEditor.tsx, ContinuousSceneEditor.tsx, ScriptSceneFields.tsx, screenplayEditing.ts, screenplayWriter.css.

- Kiểm thử theo [quy ước](giai-doan-1.md) — F · screenplay-editing-contract.cjs, input-events.cjs, B · screenplay-continuous.browser.cjs, resume-screenplay-scene.browser.cjs.
- **RED dự kiến** — Khi đang nhập, đổi UI làm tạo lại trình soạn hoặc đổi nội dung khối.
- **GREEN cần đạt** — Giữ thứ tự khối, vị trí chọn chữ, cuộn và bản sửa chưa lưu. Không nhận Enter trong lúc dùng bộ gõ, cả tên người nói và lời thoại dài vẫn đọc được.
- [x] RED editor liền mạch chưa có Scene heading và Add dialogue. GREEN `screenplay-editing-contract`, `screenplay-contract`, `screenplay-layout-contract` kiểm văn bản tiếng Việt, dấu kết hợp, khoảng trắng, speaker, ID và hoàn tác. Lỗi thao tác dựng lại từ khoá khi đổi tiếng. Bộ mô phỏng hook cung cấp ngữ cảnh VI của bộ chọn để chạy đủ hai ca hồi quy.
- [x] Đã chạy `pnpm typecheck && pnpm lint && pnpm test && pnpm build && git diff --check` trong worktree cách ly, không nạp .env. Chrome kiểm tra bộ chọn bằng bàn phím ở 320, 390, 1440 px. `pnpm test:browser:screenplay-mobile` qua với SQLite tạm và provider giả, đổi cổng thử thành 3167/8167. Tổng +292 / −122. Xem SHA và kiểm tra CI tại PR.

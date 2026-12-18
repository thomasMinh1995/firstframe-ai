# Lập và sửa dàn cảnh

Closes #___

Giai đoạn 1 · [Công việc 14](giai-doan-1.md) · `feat/bilingual-scene-outline` → `dev` · nền thực hiện `___` · sau PR 08, 12 · dự toán 465 dòng.

Dịch chọn nguồn, danh sách, ô sửa, trạng thái chưa có cảnh, di chuyển, xoá và hoàn tác. Giữ khoá staging, cấu trúc, thời lượng, giá trị do người viết nhập và ID nguồn. Phạm vi chính gồm SceneOutlineEditor.tsx, SceneHint.tsx, sceneTypes.ts, sceneOutline.css.

- Kiểm thử theo [quy ước](giai-doan-1.md) — F · scene-contract.cjs, B · scene-outline.browser.cjs, scene-outline-undo.browser.cjs.
- **RED dự kiến** — Đổi UI trong lúc sửa cảnh làm mất nội dung hoặc biến nhãn mặc định thành chữ của tác giả.
- **GREEN cần đạt** — Giữ đúng cảnh, thứ tự và nội dung qua thay đổi ngôn ngữ và hoàn tác. Tên trường và tên truy cập bằng tiếng đã chọn.
- [ ] Bằng chứng `___` · [kiểm tra chung](plan.md) `___` · thực tế `+___ / −___`, tổng ≤ 499 · tự rà soát và xác nhận CI trên SHA `___`.

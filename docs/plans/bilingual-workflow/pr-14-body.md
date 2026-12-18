# Lập và sửa dàn cảnh

Closes #546

Giai đoạn 1 · [Công việc 14](giai-doan-1.md) · `feat/bilingual-scene-outline` → `dev` · nền thực hiện `e85163f9ac5af5793c3c1ec905226f26774c3068` · sau PR 08, 12 · dự toán 465 dòng.

Dịch chọn nguồn, danh sách, ô sửa, trạng thái chưa có cảnh, di chuyển, xoá và hoàn tác. Giữ khoá staging, cấu trúc, thời lượng, giá trị do người viết nhập và ID nguồn. Phạm vi chính gồm SceneOutlineEditor.tsx, SceneHint.tsx, sceneTypes.ts, sceneOutline.css.

- Kiểm thử theo [quy ước](giai-doan-1.md) — F · scene-contract.cjs, B · scene-outline.browser.cjs, scene-outline-undo.browser.cjs.
- **RED dự kiến** — Đổi UI trong lúc sửa cảnh làm mất nội dung hoặc biến nhãn mặc định thành chữ của tác giả.
- **GREEN cần đạt** — Giữ đúng cảnh, thứ tự và nội dung qua thay đổi ngôn ngữ và hoàn tác. Tên trường và tên truy cập bằng tiếng đã chọn.
- [x] RED `scene-contract.cjs` không có Source story plan ở EN. GREEN hiển thị đúng tên nguồn và bản lịch sử, kiểm tra nguyên vẹn dữ liệu, ID và nội dung. Nhãn tab và thông báo hoàn tác theo giao diện, khóa staging và tựa cảnh đã ghi giữ nguyên.
- [x] Đã chạy `pnpm typecheck && pnpm lint && pnpm test && pnpm build && git diff --check` trong worktree cách ly, không nạp .env. Chrome kiểm tra bộ chọn bằng bàn phím ở 320, 390, 1440 px. Tổng +230 / −92. Xem SHA và kiểm tra CI tại PR.

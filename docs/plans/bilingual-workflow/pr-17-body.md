# Xem trước và nhận phương án sửa

Closes #553

Giai đoạn 1 · [Công việc 17](giai-doan-1.md) · `feat/bilingual-screenplay-proposals` → `dev` · nền thực hiện `87b05b1e2c3c261e1d1566f2a0344d8eab1421de` · sau PR 16 · dự toán 390 dòng.

Dịch phạm vi sửa, trước và sau, quay lại, nhận và lưu, lỗi phiên bản, phản hồi đến muộn. Giữ phạm vi sửa thoại và các mã từ chối của API. Phạm vi chính gồm ScreenplayProposals.tsx, ScreenplayRevisionScope.tsx, Workspace.tsx, api/routes/screenplays.py.

- Kiểm thử theo [quy ước](giai-doan-1.md) — B · screenplay-writing.browser.cjs, dialogue-revision.browser.cjs, P · test_screenplay_revisions.py.
- **RED dự kiến** — Sau khi chuyển tiếng, bản xem trước không rõ đang sửa khối nào hoặc nhãn xác nhận sai.
- **GREEN cần đạt** — Không đổi scene_id, block_ids, người nói hay phạm vi. Quay lại giữ nguyên, nguồn đổi phải xem lại, chỉ nhận khi tác giả xác nhận.
- [x] RED chọn khối hành động khi chỉ sửa thoại trả invalid_request. GREEN 58 ca backend về viết và sửa kịch bản, kiểm tra riêng contract editor và góp ý. Khoá trạng thái lưu, nhận và hoàn tác được hiển thị theo UI tại thời điểm đọc.
- [x] Đã chạy `pnpm typecheck && pnpm lint && pnpm test && pnpm build && git diff --check` trong worktree cách ly, không nạp .env. Chrome kiểm tra bộ chọn bằng bàn phím ở 320, 390, 1440 px. `pnpm test:browser:screenplay-mobile` qua với SQLite tạm và provider giả, đổi cổng thử thành 3167/8167. Tổng +302 / −94. Xem SHA và kiểm tra CI tại PR.

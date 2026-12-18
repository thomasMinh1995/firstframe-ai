# Danh sách và trao đổi dataset

Closes #572

Giai đoạn 1 · [Công việc 25](giai-doan-1.md) · `feat/bilingual-dataset-transfer` → `dev` · nền thực hiện `3846f64f28b256b3925193c9ccbf002392e2b0be` · sau PR 03, 07, 24 · dự toán 450 dòng.

Dịch bộ lọc, trạng thái tải, quyền, nhập trùng và phản hồi theo mã. Không dịch tên khoá, cột dữ liệu nguồn, đường dẫn tệp hay nội dung gói. Không đổi điều kiện xác nhận. Phạm vi chính gồm datasets/page.tsx, datasets/DatasetTransfer.tsx, datasetApi.ts, api/routes/dataset_transfer.py.

- Kiểm thử theo [quy ước](giai-doan-1.md) — F · training-download.cjs, B · ui-tools.browser.cjs, P · test_dataset_bundle.py.
- **RED dự kiến** — Đổi tiếng làm nhãn nhập hoặc tải sai tiếng hay mất bộ lọc.
- **GREEN cần đạt** — Giữ ID lựa chọn, không tự nhập lại, không đổi nội dung tệp. Lỗi và khả năng phục hồi theo UI.
- [x] RED `training-download.cjs` không có access_denied. GREEN kiểm lỗi 403 và byte JSONL, 41 ca backend về gói, xung đột, an toàn dữ liệu và xuất. Không thay dữ liệu hoặc lựa chọn nhập khi đổi tiếng.
- [x] Đã chạy `pnpm typecheck && pnpm lint && pnpm test && pnpm build && git diff --check` trong worktree cách ly, không nạp .env. Chrome kiểm tra bộ chọn bằng bàn phím ở 320, 390, 1440 px. Tổng +249 / −132. Xem SHA và kiểm tra CI tại PR.

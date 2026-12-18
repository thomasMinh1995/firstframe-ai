# Đối chiếu và hiệu chỉnh dataset

Closes #575

Giai đoạn 1 · [Công việc 26](giai-doan-1.md) · `feat/bilingual-dataset-review` → `dev` · nền thực hiện `0bd77ae699b3c11f63be3046479eea6bde7c7499` · sau PR 25 · dự toán 405 dòng.

Dịch thao tác, lịch sử, trạng thái duyệt và lỗi. Dùng định dạng ngày chung, giữ nguyên JSON, rubric, ID nhánh và dữ liệu huấn luyện. Phạm vi chính gồm datasets/OutputFields.tsx, OutputHistory.tsx, SavedBranches.tsx, JsonChanges.tsx, api/routes/datasets.py, dataset_branches.py.

- Kiểm thử theo [quy ước](giai-doan-1.md) — B · ui-tools.browser.cjs, P · test_dataset_history.py, test_dataset_corrections.py.
- **RED dự kiến** — Nhãn trong lịch sử sai tiếng hoặc so sánh thay đổi dù chỉ đổi UI.
- **GREEN cần đạt** — Hai giao diện cho cùng diff và bản xuất khi cùng dữ liệu. Không thêm bản sửa hay thay quyền duyệt.
- [x] RED test_failed_and_conflicting_records_cannot_be_selected nhận invalid_request thay vì dataset_ineligible. GREEN 23 test review, corrections, history, conflicts và typecheck đạt. Chrome 320/390/1440 đổi EN ⇄ VI tại màn dataset giữ bộ lọc, không tạo đọc thêm hay ghi dữ liệu khi đổi.
- [x] Đã chạy `pnpm typecheck && pnpm lint && pnpm test && pnpm build && git diff --check` trong worktree cách ly, không nạp .env. Chrome kiểm tra bộ chọn bằng bàn phím ở 320, 390, 1440 px. Tổng +202 / −68. Xem SHA và kiểm tra CI tại PR.

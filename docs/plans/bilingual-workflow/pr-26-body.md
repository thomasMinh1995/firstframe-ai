# Đối chiếu và hiệu chỉnh dataset

Closes #___

Giai đoạn 1 · [Công việc 26](giai-doan-1.md) · `feat/bilingual-dataset-review` → `dev` · nền thực hiện `___` · sau PR 25 · dự toán 405 dòng.

Dịch thao tác, lịch sử, trạng thái duyệt và lỗi. Dùng định dạng ngày chung, giữ nguyên JSON, rubric, ID nhánh và dữ liệu huấn luyện. Phạm vi chính gồm datasets/OutputFields.tsx, OutputHistory.tsx, SavedBranches.tsx, JsonChanges.tsx, api/routes/datasets.py, dataset_branches.py.

- Kiểm thử theo [quy ước](giai-doan-1.md) — B · ui-tools.browser.cjs, P · test_dataset_history.py, test_dataset_corrections.py.
- **RED dự kiến** — Nhãn trong lịch sử sai tiếng hoặc so sánh thay đổi dù chỉ đổi UI.
- **GREEN cần đạt** — Hai giao diện cho cùng diff và bản xuất khi cùng dữ liệu. Không thêm bản sửa hay thay quyền duyệt.
- [ ] Bằng chứng `___` · [kiểm tra chung](plan.md) `___` · thực tế `+___ / −___`, tổng ≤ 499 · tự rà soát và xác nhận CI trên SHA `___`.

# Danh sách và trao đổi dataset

Closes #___

Giai đoạn 1 · [Công việc 25](giai-doan-1.md) · `feat/bilingual-dataset-transfer` → `dev` · nền thực hiện `___` · sau PR 03, 07, 24 · dự toán 450 dòng.

Dịch bộ lọc, trạng thái tải, quyền, nhập trùng và phản hồi theo mã. Không dịch tên khoá, cột dữ liệu nguồn, đường dẫn tệp hay nội dung gói. Không đổi điều kiện xác nhận. Phạm vi chính gồm datasets/page.tsx, datasets/DatasetTransfer.tsx, datasetApi.ts, api/routes/dataset_transfer.py.

- Kiểm thử theo [quy ước](giai-doan-1.md) — F · training-download.cjs, B · ui-tools.browser.cjs, P · test_dataset_bundle.py.
- **RED dự kiến** — Đổi tiếng làm nhãn nhập hoặc tải sai tiếng hay mất bộ lọc.
- **GREEN cần đạt** — Giữ ID lựa chọn, không tự nhập lại, không đổi nội dung tệp. Lỗi và khả năng phục hồi theo UI.
- [ ] Bằng chứng `___` · [kiểm tra chung](plan.md) `___` · thực tế `+___ / −___`, tổng ≤ 499 · tự rà soát và xác nhận CI trên SHA `___`.

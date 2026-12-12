Closes #341

Mở rộng hồ sơ bằng chứng để phát hiện điểm lệch đầu tiên trên staging.

- Nhánh `qa/verify-trace-and-checkpoint-consistency` → `dev`. Dự toán 280 dòng.
- Kiểm `golden_run_evidence` · Đổi checkpoint hoặc PDF → phát hiện đúng sai lệch và ảnh thiếu.
- SHA, RED/GREEN, bằng chứng, kiểm giao diện và tổng dòng thực tế sẽ được cập nhật trước khi mở PR.

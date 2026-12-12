Closes #343

Dựng phép thử lặp lại cho riêng `outline_cut_review` từ ba request đã lưu, độc lập với bước sinh dàn cảnh.

- Nhánh `qa/replay-outline-review-benchmark` → `dev`. Dự toán 305 dòng.
- Kiểm `outline_replay` · Ba request chưa lặp lại được trên staging → so hash, 180 giây và có mẫu âm tính.
- SHA, RED/GREEN, bằng chứng, kiểm giao diện và tổng dòng thực tế sẽ được cập nhật trước khi mở PR.

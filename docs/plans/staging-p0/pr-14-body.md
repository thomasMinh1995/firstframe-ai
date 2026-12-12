Closes #350

Củng cố bước kiểm dàn cảnh khi reviewer trả JSON hợp lệ nhưng kết luận sai, bỏ sót lỗi hoặc trích nhầm cảnh.

- Nhánh `fix/validate-scene-order-and-cut-evidence` → `dev`. Dự toán 440 dòng.
- Kiểm `outline_cut` · Báo nhầm hoặc bỏ sót → đúng cảnh, thứ tự, điểm dừng và trạng thái chưa xác minh.
- SHA, RED/GREEN, bằng chứng, kiểm giao diện và tổng dòng thực tế sẽ được cập nhật trước khi mở PR.

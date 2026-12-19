# Giữ nguyên câu thoại đã khoá khi đo hành trình song ngữ

Closes #627

Giai đoạn 2 · [Bổ sung sau công việc 44](giai-doan-2.md) · `fix/bilingual-benchmark-dialogue` → `dev` · nền thực hiện `___` · sau PR 44 · dự toán 165 dòng.

Sửa bước chọn câu để thử rút gọn trong công cụ đo ngoại tuyến và cục bộ. Nếu mô hình thêm tên nhân vật, dấu trích hoặc thay dấu câu quanh lời đã khoá, bỏ qua khối ấy và tìm lời tự do tiếp theo. Ghi rõ nếu không có câu phù hợp. Giữ nguyên kết quả đo trước đó, mã ứng dụng, mẫu, prompt và ngưỡng.

- RED dự kiến — `python -m pytest -q tests/test_writing_language_benchmark.py` phát hiện công cụ chọn câu khoá bị bọc thêm lời dẫn hoặc dấu câu.
- GREEN cần đạt — Không gửi lệnh sửa khối chứa lời đã khoá. Chọn đúng câu tự do kế tiếp kể cả ở cảnh khác. Giữ bước bỏ qua cảnh im lặng. Ghi rõ khi thiếu câu phù hợp và không tính là hoàn thành. Thử cả hai tiếng, không gọi mô hình thật.
- Đối chiếu lại trên đầu vào mẫu của đợt đo đã chốt, chỉ kiểm cách chọn, không thay điểm hay trộn cấu hình. Chạy [kiểm tra chung](plan.md) và giữ tổng dưới 500 dòng.
- [ ] Bằng chứng `___` · [kiểm tra chung](plan.md) `___` · thực tế `+___ / −___`, tổng ≤ 499 · tự rà soát và xác nhận CI trên SHA `___`.

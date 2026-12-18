# Tái hiện lỗi và đo phiên bản nền

Closes #581

Giai đoạn 2 · [Công việc 29](giai-doan-2.md) · `feat/writing-language-baseline` → `dev` · nền thực hiện `___` · sau PR 28 · dự toán 430 dòng.

Tạo công cụ chạy ca có ID, nhận dữ liệu công khai, cấu hình mô hình, giới hạn lượt và thư mục mới. Tách chạy giả, phát lại và chạy thật. Lưu báo cáo tối thiểu. Chạy hai ca Vải đầu mùa và đo 32 lượt nền cho từng cấu hình định phát hành trước khi đổi logic. Phạm vi chính gồm backend/scripts/check_writing_language.py mới, bộ mẫu song ngữ và test cho công cụ.

- Kiểm thử theo [quy ước](giai-doan-1.md) — P · test_writing_language_benchmark.py mới, test_language_detection.py, test_feedback_language.py. Đo theo mục B0.
- **RED dự kiến** — Chưa có báo cáo tách ngôn ngữ thực tế từng bước khỏi trạng thái hợp lệ và lỗi góp ý.
- **GREEN cần đạt** — Chạy lại có đủ mẫu số, tệp riêng, model, SHA, prompt, hướng và lý do lỗi. HTTP 200 hoặc kết quả tạm chưa đủ để ghi nhận thành công. Lưu cả trường hợp không tái hiện.
- [ ] Bằng chứng `___` · [kiểm tra chung](plan.md) `___` · thực tế `+___ / −___`, tổng ≤ 499 · tự rà soát và xác nhận CI trên SHA `___`.

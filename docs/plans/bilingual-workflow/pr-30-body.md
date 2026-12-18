# Xác định và lưu đích của lượt mới

Closes #582

Giai đoạn 2 · [Công việc 30](giai-doan-2.md) · `feat/resolve-writing-language` → `dev` · nền thực hiện `___` · sau PR 29 · dự toán 440 dòng.

Dùng một hàm xác định `vi` hoặc `en`, chuyển thành Vietnamese hoặc English khi tạo prompt. Lưu `target_language` trên kết quả mới, trả `writing_targets` và khai báo `writing_language` tuỳ chọn cho kịch bản. Giữ cách đọc giá trị cũ và khoá nội dung auto. Phạm vi chính gồm application/language.py, api/schemas/projects.py, api/schemas/story.py, api/schemas/screenplays.py, api/routes/generate.py, application/workflow.py.

- Kiểm thử theo [quy ước](giai-doan-1.md) — P · test_language_detection.py, test_projects.py, test_generate_workflow.py, test_writing_target.py mới.
- **RED dự kiến** — Không biết tiếng thực tế cần dùng cho lượt auto sau khi mở lại, hoặc thay đổi dạng lưu cũ.
- **GREEN cần đạt** — Bản cũ thiếu trường vẫn dùng auto. Ưu tiên lựa chọn tay. Đầu vào mơ hồ cho chọn tay trước khi gọi. Mở lại không ghi và client cũ không đặt lại ngôn ngữ.
- [ ] Bằng chứng `___` · [kiểm tra chung](plan.md) `___` · thực tế `+___ / −___`, tổng ≤ 499 · tự rà soát và xác nhận CI trên SHA `___`.

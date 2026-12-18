# Phát hiện đầu ra sai tiếng và giữ bản gốc

Closes #586

Giai đoạn 2 · [Công việc 34](giai-doan-2.md) · `feat/generated-language-checks` → `dev` · nền thực hiện `___` · sau PR 29, 30, 33 · dự toán 460 dòng.

Giữ kiểm hệ chữ hiện có. Thêm kiểm theo trường và theo đoạn cho Việt và Anh cùng hệ Latin. Loại trừ đúng nguyên văn, tên và trường nguồn. Dùng ba kết quả khớp, sai rõ, chưa đủ căn cứ. Chuẩn bị luồng lỗi trước khi nối từng bước. Phạm vi chính gồm application/language.py, kiểm tra nội dung mới, mã lỗi API, projectsApi.ts.

- Kiểm thử theo [quy ước](giai-doan-1.md) — P · test_generated_language.py mới, test_screenplay_writing.py, F · progress.cjs.
- **RED dự kiến** — Một cảnh mới toàn tiếng Việt vẫn qua kiểm hệ chữ khi yêu cầu tiếng Anh. Tên Việt trong câu Anh có thể bị gắn cờ nhầm.
- **GREEN cần đạt** — Bắt sai rõ cả hai hướng, giữ ngoại lệ hợp lệ, có mã lỗi phục hồi. Mẫu ngắn không bị tự sửa hoặc tự chặn. Đo báo nhầm riêng trên bộ chưa dùng chỉnh quy tắc.
- [ ] Bằng chứng `___` · [kiểm tra chung](plan.md) `___` · thực tế `+___ / −___`, tổng ≤ 499 · tự rà soát và xác nhận CI trên SHA `___`.

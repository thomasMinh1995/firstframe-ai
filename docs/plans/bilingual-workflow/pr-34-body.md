# Phát hiện đầu ra sai tiếng và giữ bản gốc

Closes #586

Giai đoạn 2 · [Công việc 34](giai-doan-2.md) · `feat/generated-language-checks` → `dev` · nền thực hiện `2818437b388339213ead9498b3d17efbcc58dcc5` · sau PR 29, 30, 33 · dự toán 460 dòng.

Giữ kiểm hệ chữ hiện có. Thêm kiểm theo trường và theo đoạn cho Việt và Anh cùng hệ Latin. Loại trừ đúng nguyên văn, tên và trường nguồn. Dùng ba kết quả khớp, sai rõ, chưa đủ căn cứ. Chuẩn bị luồng lỗi trước khi nối từng bước. Phạm vi chính gồm application/language.py, kiểm tra nội dung mới, mã lỗi API, projectsApi.ts.

- Kiểm thử theo [quy ước](giai-doan-1.md) — P · test_generated_language.py mới, test_screenplay_writing.py, F · progress.cjs.
- **RED dự kiến** — Một cảnh mới toàn tiếng Việt vẫn qua kiểm hệ chữ khi yêu cầu tiếng Anh. Tên Việt trong câu Anh có thể bị gắn cờ nhầm.
- **GREEN cần đạt** — Bắt sai rõ cả hai hướng, giữ ngoại lệ hợp lệ, có mã lỗi phục hồi. Mẫu ngắn không bị tự sửa hoặc tự chặn. Đo báo nhầm riêng trên bộ chưa dùng chỉnh quy tắc.
- [x] RED trên 2818437, hai đoạn sai tiếng cùng hệ Latin lọt kiểm, đổi cờ giữ nguyên cấu hình và client báo lỗi chung. Sau khi sửa, `pytest` qua 216 ca gồm 213 ca trong kho và 3 đối chứng tạm, có cả phân nhóm đoạn ngắn, nguồn trích, cấu hình nháp, HTTP, NDJSON và API cũ. Kiểm client qua generated-language.cjs và progress.cjs. `python -m scripts.audit_generated_language` xác nhận 0/1.544 chuỗi giao diện nhầm tiếng và 519 chưa đủ căn cứ, xem [cách đo](../../evaluations/writing-language/checks.md). Phát lại hai ca B0 không gọi mô hình. Cờ `FIRSTFRAME_BILINGUAL_AI` mặc định tắt. Các bước tạo văn bản được nối lần lượt ở phần 35–40.
- [x] Đã chạy `pnpm typecheck && pnpm lint && pnpm test && pnpm build && git diff --check` trong worktree cách ly, không nạp .env. Tổng +365 / −5. Xem SHA và kiểm tra CI tại PR.

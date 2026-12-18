# Tái hiện lỗi và đo phiên bản nền

Closes #581

Giai đoạn 2 · [Công việc 29](giai-doan-2.md) · `feat/writing-language-baseline` → `dev` · nền thực hiện `180612ad270b23ba7fbde9b9127646e7fa4bdf8e` · sau PR 28 · dự toán 430 dòng.

Tạo công cụ chạy ca có ID, nhận dữ liệu công khai, cấu hình mô hình, giới hạn lượt và thư mục mới. Tách chạy giả, phát lại và chạy thật. Lưu báo cáo tối thiểu. Chạy hai ca Vải đầu mùa và đo 32 lượt nền cho từng cấu hình định phát hành trước khi đổi logic. Phạm vi chính gồm backend/scripts/check_writing_language.py mới, bộ mẫu song ngữ và test cho công cụ.

- Kiểm thử theo [quy ước](giai-doan-1.md) — P · test_writing_language_benchmark.py mới, test_language_detection.py, test_feedback_language.py. Đo theo mục B0.
- **RED dự kiến** — Chưa có báo cáo tách ngôn ngữ thực tế từng bước khỏi trạng thái hợp lệ và lỗi góp ý.
- **GREEN cần đạt** — Chạy lại có đủ mẫu số, tệp riêng, model, SHA, prompt, hướng và lý do lỗi. HTTP 200 hoặc kết quả tạm chưa đủ để ghi nhận thành công. Lưu cả trường hợp không tái hiện.
- [x] RED trên `180612a` với `pytest -q tests/test_writing_language_benchmark.py` có 3 lỗi do thiếu công cụ. GREEN có 37 ca đạt khi chạy lại cùng `test_language_detection.py` và `test_feedback_language.py`. Trên `ff7c40a`, backend đầy đủ đạt 4.181 ca, bỏ qua 1. Hai nền có cùng backend, prompt và README. Đo trên `ff7c40a` bằng `python backend/scripts/check_writing_language.py --mode live --case diagnostic --max-calls 32 --out <thư-mục-mới>` và lặp với `--case matrix` ở thư mục khác. Hai ca chẩn đoán dùng 8 lần gọi, đều lưu được khung nhưng góp ý bị từ chối do kiểm chứng quyết định và đề xuất. Phát lại hai ca không gọi mô hình. Đủ 32/32 hành trình B0 với 375 lần gọi Qwen cục bộ. Chỉ lưu dữ liệu thô ngoài Git. Nhóm H được giữ kín đến khi chốt G2.
- [x] Đã chạy `pnpm typecheck && pnpm lint && pnpm test && pnpm build && git diff --check` trong worktree cách ly, không nạp .env. Tổng +369 / −2. Xem SHA và kiểm tra CI tại PR.

# Xác định và lưu đích của lượt mới

Closes #582

Giai đoạn 2 · [Công việc 30](giai-doan-2.md) · `feat/resolve-writing-language` → `dev` · nền thực hiện `4db8fedb998b4f575a1c907292b232287bad2fe4` · sau PR 29 · dự toán 440 dòng.

Dùng một hàm xác định `vi` hoặc `en`, chuyển thành Vietnamese hoặc English khi tạo prompt. Lưu `target_language` trên kết quả mới, trả `writing_targets` và khai báo `writing_language` tuỳ chọn cho kịch bản. Giữ cách đọc giá trị cũ và khoá nội dung auto. Phạm vi chính gồm application/language.py, api/schemas/projects.py, api/schemas/story.py, api/schemas/screenplays.py, api/routes/generate.py, application/workflow.py.

- Kiểm thử theo [quy ước](giai-doan-1.md) — P · test_language_detection.py, test_projects.py, test_generate_workflow.py, test_writing_target.py mới.
- **RED dự kiến** — Không biết tiếng thực tế cần dùng cho lượt auto sau khi mở lại, hoặc thay đổi dạng lưu cũ.
- **GREEN cần đạt** — Bản cũ thiếu trường vẫn dùng auto. Ưu tiên lựa chọn tay. Đầu vào mơ hồ cho chọn tay trước khi gọi. Mở lại không ghi và client cũ không đặt lại ngôn ngữ.
- [x] RED trên `4db8fed` khi chạy `pytest -q tests/test_writing_target.py` có 8 lỗi thiếu đích. GREEN cùng các ca liên quan đạt 156, gồm luồng NDJSON, demo, dữ liệu sửa và đối chiếu riêng 9 PDF cũ khớp từng byte. Đã sửa phát lại demo chỉ chuyển trường nội dung sang StoryDraft. Toàn bộ backend đạt 4.189, bỏ qua 1, có 7 cảnh báo. Trình đọc G1 mở được và yêu cầu lưu cũ bảo toàn dữ liệu G2 trên SQLite thử. Backend G1 từ chối trường mới khi đọc ngược. Khi quay lui cần giữ mã đọc tương thích.
- [x] Đã chạy `pnpm typecheck && pnpm lint && pnpm test && pnpm build && git diff --check` trong worktree cách ly, không nạp .env. Chrome kiểm tra bộ chọn bằng bàn phím ở 320, 390, 1440 px. `pnpm test:browser:screenplay-mobile` qua với SQLite tạm và provider giả, đổi cổng thử thành 3267/8267. Đã chạy toàn bộ `python -m pytest -q` trong backend với SQLite tạm. Tổng +191 / −29. Xem SHA và kiểm tra CI tại PR.

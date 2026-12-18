# Viết và sửa đúng tiếng trong từng phạm vi

Closes #590

Giai đoạn 2 · [Công việc 38](giai-doan-2.md) · `fix/bilingual-scene-writer` → `dev` · nền thực hiện `93d7fc7059d2e75e5cdda21bf6051f580c29a57c` · sau PR 31, 34, 37 · dự toán 470 dòng.

Dùng đích của lệnh cho cảnh đầy đủ, khối, thoại, ghép nhịp và phiên bản rút gọn ngữ cảnh. Xử lý cả hai chiều, tránh dịch lại hành động đã đúng tiếng hoặc chép nguyên hành động khác tiếng khi cần sáng tác mới. Chỉ kiểm phần mới sau ghép. Phạm vi chính gồm application/screenplay_writing.py, screenplay_composition.py, screenplay_revisions.py, prompt viết và ghép cảnh.

- Kiểm thử theo [quy ước](giai-doan-1.md) — P · test_screenplay_writing.py, test_multiscene_writing.py, test_screenplay_composition.py, test_screenplay_revisions.py, test_screenplay_context.py.
- **RED dự kiến** — Đích Anh nhưng action và thoại Việt vẫn chuyển sang ready hoặc lời trích tiếng Anh trong văn bản Việt bị sửa.
- **GREEN cần đạt** — Chỉ khối yêu cầu được đề xuất. Giữ ID, nguyên văn ngoài phạm vi và người nói khi sửa thoại. Sai tiếng rõ không chuyển ready. Đường tự động dùng chung quy tắc.
- [x] RED trên 93d7fc7 có 25/28 ca đầu trượt, thêm 6 ca gồm cả lỗi nhận nhầm từ đầu câu là lời kết. GREEN 942 ca backend, 34 ca mới, 7 cảnh báo Pydantic ở fixture thoại. Tách lời đã duyệt khỏi diễn xuất mới, giữ ID và người nói khi sửa riêng thoại, giữ câu chốt và từ chối sai đích trước khi cho nhận. Chỉ dịch nhịp xác định khác tiếng, trong cùng lần gọi. 32 cặp kiểm tra HTTP với provider giả qua trước phần nhãn PDF. Phát lại B0-vi chặn action cảnh 1 sai tiếng. Đây là phát lại, chưa đo chất lượng sinh mới. Có kiểm ngữ cảnh rút gọn ở backend và screenplay-context.browser.cjs.
- [x] Đã chạy `pnpm typecheck && pnpm lint && pnpm test && pnpm build && git diff --check` trong worktree cách ly, không nạp .env. Chrome kiểm tra bộ chọn bằng bàn phím ở 320, 390, 1440 px. `pnpm test:browser:screenplay-mobile` qua với SQLite tạm và provider giả, đổi cổng thử thành 3267/8267. Kiểm thêm writing-language.browser.cjs. Tổng +434 / −13. Xem SHA và kiểm tra CI tại PR.

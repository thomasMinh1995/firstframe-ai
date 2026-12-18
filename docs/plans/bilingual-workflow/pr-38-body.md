# Viết và sửa đúng tiếng trong từng phạm vi

Closes #590

Giai đoạn 2 · [Công việc 38](giai-doan-2.md) · `fix/bilingual-scene-writer` → `dev` · nền thực hiện `___` · sau PR 31, 34, 37 · dự toán 470 dòng.

Dùng đích của lệnh cho cảnh đầy đủ, khối, thoại, ghép nhịp và phiên bản rút gọn ngữ cảnh. Xử lý cả hai chiều, tránh dịch lại hành động đã đúng tiếng hoặc chép nguyên hành động khác tiếng khi cần sáng tác mới. Chỉ kiểm phần mới sau ghép. Phạm vi chính gồm application/screenplay_writing.py, screenplay_composition.py, screenplay_revisions.py, prompt viết và ghép cảnh.

- Kiểm thử theo [quy ước](giai-doan-1.md) — P · test_screenplay_writing.py, test_multiscene_writing.py, test_screenplay_composition.py, test_screenplay_revisions.py, test_screenplay_context.py.
- **RED dự kiến** — Đích Anh nhưng action và thoại Việt vẫn chuyển sang ready hoặc lời trích tiếng Anh trong văn bản Việt bị sửa.
- **GREEN cần đạt** — Chỉ khối yêu cầu được đề xuất. Giữ ID, nguyên văn ngoài phạm vi và người nói khi sửa thoại. Sai tiếng rõ không chuyển ready. Đường tự động dùng chung quy tắc.
- [ ] Bằng chứng `___` · [kiểm tra chung](plan.md) `___` · thực tế `+___ / −___`, tổng ≤ 499 · tự rà soát và xác nhận CI trên SHA `___`.

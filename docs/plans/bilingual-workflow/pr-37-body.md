# Dàn cảnh và gợi ý dàn dựng hai chiều

Closes #589

Giai đoạn 2 · [Công việc 37](giai-doan-2.md) · `fix/bilingual-scene-development` → `dev` · nền thực hiện `___` · sau PR 31, 34, 35 · dự toán 455 dòng.

Kiểm danh sách, thêm, phát triển, sửa riêng một cảnh và dàn dựng. Truyền cùng đích qua bước sửa có sẵn. Tách nhãn kỹ thuật khỏi dữ liệu. Giữ số cảnh, phân bổ giây, hành động chốt, thứ tự và nguồn. Phạm vi chính gồm application/scene_suggestions.py, scene_staging.py, outline_cuts.py, scene_evidence.py, prompt dàn cảnh.

- Kiểm thử theo [quy ước](giai-doan-1.md) — P · test_scene_suggestions.py, test_scene_staging.py, test_scene_count.py, test_scene_allocations.py, test_pre_cut.py.
- **RED dự kiến** — Bước sửa cảnh hoặc gợi ý dàn dựng chèn câu Việt vào đề xuất Anh, hoặc sao chép hành động sai đích.
- **GREEN cần đạt** — Kiểm cả kết quả sau khi ghép, giữ trường đã có của tác giả. Từ chối đề xuất sai rõ, nêu đúng cảnh, không thay bản đã lưu hoặc mất điểm cắt.
- [ ] Bằng chứng `___` · [kiểm tra chung](plan.md) `___` · thực tế `+___ / −___`, tổng ≤ 499 · tự rà soát và xác nhận CI trên SHA `___`.

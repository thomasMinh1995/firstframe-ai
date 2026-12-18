# Dùng lựa chọn mới khi viết từ nguồn cũ

Closes #583

Giai đoạn 2 · [Công việc 31](giai-doan-2.md) · `fix/current-writing-target` → `dev` · nền thực hiện `___` · sau PR 30 · dự toán 470 dòng.

Đưa đích máy chủ đã chốt vào mọi lệnh thủ công, kể cả gợi ý, sửa theo khối, góp ý và stream. Giữ ngữ cảnh của đúng phiên bản, kiểm revision, ID yêu cầu và quyền nhận lại. Ghi `writing_language` khi bắt đầu viết, nhận phương án hoặc lưu sửa tay có thay đổi văn bản. Bảo toàn tiếng nguồn và phiên bản được khôi phục. Phạm vi chính gồm api/routes/projects.py, screenplays.py, screenplay_reviews.py, application/scene_suggestions.py, scene_staging.py, screenplay_writing.py, screenplay_review.py.

- Kiểm thử theo [quy ước](giai-doan-1.md) — P · test_writing_target.py, test_scene_suggestions.py, test_scene_staging.py, test_screenplay_writing.py, test_screenplay_review.py.
- **RED dự kiến** — Sau khi đổi VI sang EN, lệnh viết hoặc góp ý cảnh cũ vẫn gửi Vietnamese.
- **GREEN cần đạt** — Đổi hai chiều gửi đúng đích và cùng ngữ cảnh cũ. Auto theo ý tưởng nguồn. Lệnh lặp cùng ID không gọi lần hai. Lượt cũ không thể nhận vào nguồn khác. Đổi lựa chọn đơn thuần không sửa `writing_language`.
- [ ] Bằng chứng `___` · [kiểm tra chung](plan.md) `___` · thực tế `+___ / −___`, tổng ≤ 499 · tự rà soát và xác nhận CI trên SHA `___`.

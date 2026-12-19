# Dùng lựa chọn mới khi viết từ nguồn cũ

Closes #583

Giai đoạn 2 · [Công việc 31](giai-doan-2.md) · `fix/current-writing-target` → `dev` · nền thực hiện `25351c201dcb3a48dd340cb59c5253d8309040b5` · sau PR 30 · dự toán 470 dòng.

Đưa đích máy chủ đã chốt vào mọi lệnh thủ công, kể cả gợi ý, sửa theo khối, góp ý và stream. Giữ ngữ cảnh của đúng phiên bản, kiểm revision, ID yêu cầu và quyền nhận lại. Ghi `writing_language` khi bắt đầu viết, nhận phương án hoặc lưu sửa tay có thay đổi văn bản. Bảo toàn tiếng nguồn và phiên bản được khôi phục. Phạm vi chính gồm api/routes/projects.py, screenplays.py, screenplay_reviews.py, application/scene_suggestions.py, scene_staging.py, screenplay_writing.py, screenplay_review.py.

- Kiểm thử theo [quy ước](giai-doan-1.md) — P · test_writing_target.py, test_scene_suggestions.py, test_scene_staging.py, test_screenplay_writing.py, test_screenplay_review.py.
- **RED dự kiến** — Sau khi đổi VI sang EN, lệnh viết hoặc góp ý cảnh cũ vẫn gửi Vietnamese.
- **GREEN cần đạt** — Đổi hai chiều gửi đúng đích và cùng ngữ cảnh cũ. Auto theo ý tưởng nguồn. Lệnh lặp cùng ID không gọi lần hai. Lượt cũ không thể nhận vào nguồn khác. Đổi lựa chọn đơn thuần không sửa `writing_language`.
- [x] RED trên `3512920` và `25351c2` với `pytest -q tests/test_saved_writing_target.py` đều có 14 ca lỗi. GREEN chạy lại trên nền mới cùng các suite ngôn ngữ, dàn cảnh, biên tập, góp ý, dự án, nháp, Vertex giả lập và khôi phục đạt 370 ca. Kiểm VI ↔ EN, auto theo nguồn cũ, stream, hai thẻ, ID lặp, hoàn tác, lịch sử, client cũ và trường đích sai dù khóa nội dung khớp. Tách lỗi chọn tiếng trước checkpoint khỏi xung đột người thực hiện hành động và xác nhận cả hai đều không gửi mô hình. `screenplay-context.browser.cjs` dùng dữ liệu thử riêng để kiểm ảnh và bàn phím.
- [x] Đã chạy `pnpm typecheck && pnpm lint && pnpm test && pnpm build && git diff --check` trong worktree cách ly, không nạp .env. Chrome kiểm tra bộ chọn bằng bàn phím ở 320, 390, 1440 px. `pnpm test:browser:screenplay-mobile` qua với SQLite tạm và provider giả, đổi cổng thử thành 3267/8267. Tổng +302 / −14. Xem SHA và kiểm tra CI tại PR.

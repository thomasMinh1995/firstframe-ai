# Dàn cảnh và gợi ý dàn dựng hai chiều

Closes #589

Giai đoạn 2 · [Công việc 37](giai-doan-2.md) · `fix/bilingual-scene-development` → `dev` · nền thực hiện `1240d980dcf3d345cfec31f645fbf269e408e63b` · sau PR 31, 34, 35 · dự toán 455 dòng.

Kiểm danh sách, thêm, phát triển, sửa riêng một cảnh và dàn dựng. Truyền cùng đích qua bước sửa có sẵn. Tách nhãn kỹ thuật khỏi dữ liệu. Giữ số cảnh, phân bổ giây, hành động chốt, thứ tự và nguồn. Phạm vi chính gồm application/scene_suggestions.py, scene_staging.py, outline_cuts.py, scene_evidence.py, prompt dàn cảnh.

- Kiểm thử theo [quy ước](giai-doan-1.md) — P · test_scene_suggestions.py, test_scene_staging.py, test_scene_count.py, test_scene_allocations.py, test_pre_cut.py.
- **RED dự kiến** — Bước sửa cảnh hoặc gợi ý dàn dựng chèn câu Việt vào đề xuất Anh, hoặc sao chép hành động sai đích.
- **GREEN cần đạt** — Kiểm cả kết quả sau khi ghép, giữ trường đã có của tác giả. Từ chối đề xuất sai rõ, nêu đúng cảnh, không thay bản đã lưu hoặc mất điểm cắt.
- [x] RED trên 1240d98 có 29 ca đầu trượt, bổ sung các ca điểm cắt, người nói và lời dẫn nhiều câu. GREEN 751 ca backend gồm 41 ca mới, 7 cảnh báo từ fixture thoại. Phát lại L1 Việt sang Anh bắt sai trường goal cảnh 1. Không gọi thêm AI khi sai tiếng. Chỉ nhận mốc mở hoặc đóng khác tiếng khi nhận diện được đúng nhân vật, động từ và vật, còn lại giữ kiểm nguyên văn. Đối chiếu 32 cặp giao diện qua HTTP với AI giả trước bước chốt PDF. Chrome kiểm nội dung lưu sau khi dùng và hoàn tác. Hai bài trình duyệt cũ chờ điều hướng và lưu tay được kiểm thêm bằng bản tạm dùng luồng hiện tại, gồm xung đột hai thẻ, lỗi mạng và thao tác ở ba độ rộng.
- [x] Đã chạy `pnpm typecheck && pnpm lint && pnpm test && pnpm build && git diff --check` trong worktree cách ly, không nạp .env. Chrome kiểm tra bộ chọn bằng bàn phím ở 320, 390, 1440 px. `pnpm test:browser:screenplay-mobile` qua với SQLite tạm và provider giả, đổi cổng thử thành 3267/8267. Kiểm thêm writing-language.browser.cjs. Tổng +456 / −27. Xem SHA và kiểm tra CI tại PR.

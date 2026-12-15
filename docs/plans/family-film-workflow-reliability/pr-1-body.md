## Sửa đúng phần vượt mốc khi sinh lại dàn cảnh

Closes #329 · `fix/retry-outline-with-cut-violations` → dev `75915626dcbd23649fb2ad38f14c016aca7504d0` · Dự toán 350 dòng.

Hai dàn cảnh của lượt 301 giây đều có một cử chỉ sau khi buông tay. Gửi lại số cảnh, câu, yêu cầu và đoạn vượt mốc. Dừng nếu lần hai vẫn vi phạm. Giữ trạng thái đồng thời và phân biệt dừng với buông. Nhận diện lần kéo bằng tay còn lại, kể cả khi văn bản có dấu tách rời.

Phát lại cục bộ cả hai bản. Đếm đúng 2 lần, chặn ở câu 6 cảnh 1. Đối chứng thay riêng câu 6 bằng hành động dừng tay thì cảnh 1 qua. Chưa dùng lượt đối chứng để kết luận chất lượng sinh mới.

- `python -m pytest -q tests/test_retry_scene_cut.py tests/test_pre_cut.py`. 18/27 trượt trên dev, sau sửa 27/27 và 362 bài liên quan đạt. Toàn bộ backend trước lần rà khoảng trắng cuối đạt 2.698 bài, 1 bỏ qua. CI kiểm toàn bộ trên head.
- Dùng checkout sạch, tắt dotenv, SQLite và dữ liệu QA tạm. Frontend đạt typecheck, lint, 39 bộ test, build và git diff --check. Kiểm trình duyệt luồng kịch bản 320 và 390 px đạt 50/50. Tự review diff trên GitHub và kiểm đúng SHA trước khi squash.
- Giới hạn diff. Tổng 258 dòng (thêm 251, xóa 7). Đã chạy `git diff --check origin/dev...HEAD` và `git diff --numstat origin/dev...HEAD`.

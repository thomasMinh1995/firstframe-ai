## Đếm đúng lượt kéo của nhân vật trước điểm dừng

Closes #461 · `fix/count-performed-pulls-before-scene-cut` → dev `f3d2fbc7f905387ad6b4ba1686e4006e0901cd27` · Dự kiến 230 dòng.

Nhận dạng thao tác dùng tay trái và tay phải trong cả yêu cầu lẫn hành động. Kiểm thêm động tác sau khi dừng tay, kể cả trong cùng một câu. Phân biệt trạng thái của khóa kéo, lời thoại, hành động phủ định, sai người và sai số lần. Giữ nguyên các giới hạn gọi AI.

- `python -m pytest -q tests/test_performed_pulls.py tests/test_retry_scene_cut.py tests/test_pre_cut.py`. 25/48 kiểm thử mới trượt trên dev, sau sửa đạt 48/48 và 242 bài liên quan. Backend đạt 2.834 bài, bỏ qua một bài lịch sử, 7 cảnh báo.
- Checkout riêng, tắt dotenv, dữ liệu và SQLite tạm. Frontend đạt `pnpm typecheck && pnpm lint && pnpm test && pnpm build && git diff --check`. Kiểm luồng kịch bản ở 320 và 390 px đạt 50/50.
- Đã đối chiếu băm phản hồi với trace #460. Cả hai ứng viên đều đếm đúng 2 lần, chín đối chứng mỗi ứng viên đạt. Lặp lời dẫn và điểm nối thuộc #462. Chưa kết luận 9/9 mốc của kịch bản.
- Kiểm `git diff --check origin/dev...HEAD` và `git diff --numstat origin/dev...HEAD`. Tổng 197 dòng thay đổi (thêm 192, xóa 5). Soát diff GitHub và CI ở đúng head trước khi squash.

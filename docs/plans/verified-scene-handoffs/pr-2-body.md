## Chặn lặp hành động nối cảnh và lời dẫn trước câu cuối

Closes #462 · `fix/prevent-repeated-handoffs-and-dialogue-cues` → dev `1a500e31a00d0c0a0332dd4d7640176632646707` · Dự kiến 350 dòng.

Kiểm chỗ chuyển cảnh trước Writer. Nếu cùng người bước đến hai lần, yêu cầu sửa nhịp nối và giữ cảnh sau. Chặn diễn lại điểm dừng tay, chỉ ghép câu đã chốt vào đúng lời dẫn và người nghe. Không gộp hai cuộc trao đổi khác nhau.

- `python -m pytest -q tests/test_outline_handoff_cues.py tests/test_preserve_valid_scenes.py tests/test_outline_cut_handoff.py`. 25/46 kiểm thử mới trượt trên dev, sau sửa đạt 46/46, nhóm liên quan đạt 381 bài, thêm 13 bài dẫn chứng. Backend đạt 2.880 bài, bỏ qua một bài lịch sử, 7 cảnh báo.
- Checkout riêng, tắt dotenv, dữ liệu và SQLite tạm. Frontend đạt `pnpm typecheck && pnpm lint && pnpm test && pnpm build && git diff --check`. Kiểm luồng kịch bản ở 320 và 390 px đạt 50/50.
- Phát lại hai ứng viên #460 khớp mã băm. Cả hai lặp bước đến của người cha. Đối chứng chỉ sửa điểm nối giữ nguyên cảnh hai, đúng một lời dẫn và một câu khóa. Khâu kiểm dàn cảnh bằng mô hình được mô phỏng ở đối chứng.
- Kiểm `git diff --check origin/dev...HEAD` và `git diff --numstat origin/dev...HEAD`. Tổng 271 dòng thay đổi (thêm 257, xóa 14). Soát diff GitHub và CI ở đúng head trước khi squash.

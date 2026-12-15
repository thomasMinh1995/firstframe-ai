## Giữ nguyên cảnh đạt và kiểm lại điểm nối

Closes #350 · `fix/preserve-valid-scenes-on-outline-retry` → dev `818b8beed65d7021a6e4382204d3d4f98a86fe86` · Dự toán 320 dòng.

Gán lỗi sớm cho cảnh đã thực hiện, kèm vị trí lặp ở cảnh sau. Sửa đúng cảnh rồi kiểm lại cả dàn cảnh. Kiểm mã băm cảnh giữ lại gồm ID và nhịp nối, giây chốt theo brief và theo ID sau duyệt. Chuẩn hóa Unicode khi so khớp, giữ nguyên văn bản lưu.

Phát lại ba yêu cầu A/B gốc ở bộ kiểm xác định. Chặn cả ba, đối chứng hợp lệ qua. B lượt hai giữ cảnh sau, chỉ ra thao tác bị làm sớm và bằng chứng lặp. B lượt một còn cảnh báo bổ sung thiếu nhịp nhận ra, tách khỏi điểm gốc. Không gọi lại model.

- `python -m pytest -q tests/test_preserve_valid_scenes.py tests/test_pre_cut.py tests/test_staging_scene_evidence.py tests/test_scene_allocations.py`. 15/17 trượt trên dev, sau sửa 17/17 và 296 kiểm thử liên quan đạt. Backend 2.727 đạt, 1 bỏ qua.
- Dùng checkout sạch, tắt dotenv, SQLite và dữ liệu QA tạm. Frontend đạt typecheck, lint, 39 bộ test, build và git diff --check. Kiểm trình duyệt luồng kịch bản 320 và 390 px đạt 50/50. Tự review diff trên GitHub và kiểm đúng SHA trước khi squash.
- Giới hạn diff. Tổng 196 dòng (thêm 174, xóa 22). Đã chạy `git diff --check origin/dev...HEAD` và `git diff --numstat origin/dev...HEAD`.

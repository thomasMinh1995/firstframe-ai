## Giữ nguyên cảnh đạt và kiểm lại điểm nối

Closes #350 · `fix/preserve-valid-scenes-on-outline-retry` → `dev` · Dự toán 320 dòng

Kiểm lỗi đầu, giữa và cuối. Bảo toàn ID, nội dung, số giây và điểm nối của cảnh hợp lệ, đối chiếu mã băm. Nếu sửa làm thay đổi trạng thái nối, chặn trước Writer. Phát lại ba yêu cầu A/B và đối chứng hợp lệ.

- Nền dev ___ · Kiểm `python -m pytest -q tests/test_pre_cut.py tests/test_staging_scene_evidence.py` · Trước/sau ___
- Môi trường, kiểm hồi quy và bằng chứng ___
- Tự review, CI và số dòng ___

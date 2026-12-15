## Phát triển phần thân theo thời lượng đã chốt

Refs #297 · `fix/develop-screenplay-beats-within-scene-time` → dev · 450 dòng dự kiến.

Tái hiện hai bản phát lại ngắn hơn mục tiêu. Kiểm lựa chọn, phản ứng và thay đổi nhìn thấy được trước mốc cuối. Giữ cảnh, thứ tự, đạo cụ, im lặng, tương tác và câu kết. Không kéo dài bằng cử chỉ lặp hay áp số từ và số câu thoại. Kiểm hai phim gia đình 120–180 giây. Báo riêng thời gian thoại, hành động, giả định và phần chưa được diễn thử. Tách kiểm v1 và phần được sáng tạo theo v1.1.

Dự kiến kiểm `python -m pytest -q tests/test_scene_performance_budget.py tests/test_duration_writer.py tests/test_scene_development.py` cùng các yêu cầu trong [kế hoạch](plan.md). Ghi SHA nền, kết quả và kích thước diff khi triển khai.
